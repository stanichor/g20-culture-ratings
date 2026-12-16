"""Reproduce the two-factor model and figure in How Americans Rate G20 Countries' Cultures."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize

from plot import save_figure

ROOT = Path(__file__).resolve().parent
DOMAINS = ["Athletes", "Music", "Food"]
FACTORS = ["Familiarity", "Favorability"]


def indicators(path):
    data = pd.read_csv(path)
    values = data[["positive", "neutral", "negative", "no_opinion"]]
    if (set(data.domain) != set(DOMAINS) or data.country.nunique() != 18
            or len(data) != 54 or data.isna().any().any()
            or data.duplicated(["country", "domain"]).any()
            or not ((values >= 0) & (values <= 100)).all().all()):
        raise ValueError("Expected complete percentages for 18 countries × 3 domains.")
    # Rounded percentages and omitted answers make 100 - no_opinion inexact.
    data["Familiarity"] = data.positive + data.neutral + data.negative
    if not data.Familiarity.between(1, 100).all():
        raise ValueError("Invalid total of expressed ratings.")
    data["Favorability"] = 100 * data.positive / data.Familiarity
    return data.pivot(index="country", columns="domain", values=FACTORS).reindex(
        columns=pd.MultiIndex.from_product([FACTORS, DOMAINS])
    )


# Rows 0–2 measure familiarity, rows 3–5 measure favorability in the same order.
ROWS = np.arange(6)
FACTOR = ROWS // 3
PAIR = np.arange(3)


def matrices(params):
    loadings = np.zeros((6, 2))
    loadings[ROWS, FACTOR] = params[:6]
    # Standardized Cholesky parameterization of the factor correlation.
    factor = np.array([[1., 0.], [params[6], 1.]])
    phi = factor @ factor.T
    scale = np.sqrt(phi.diagonal())
    phi /= np.outer(scale, scale)
    # Fit a correlation matrix, so the six observed variances stay at one.
    theta = np.diag(1 - (loadings @ phi @ loadings.T).diagonal())
    theta[PAIR, PAIR + 3] = theta[PAIR + 3, PAIR] = params[7:]
    return loadings, phi, theta


def objective(params, observed):
    """Maximum likelihood discrepancy and gradient for this loading pattern."""
    lam, phi, theta = matrices(params)
    try:
        np.linalg.cholesky(theta)
    except np.linalg.LinAlgError:
        return 1e12, np.zeros_like(params)
    sigma = lam @ phi @ lam.T + theta
    chol = cho_factor(sigma, lower=True)
    value = (2 * np.log(chol[0].diagonal()).sum()
             - 2 * np.log(cho_factor(observed, lower=True)[0].diagonal()).sum()
             + np.trace(cho_solve(chol, observed)) - len(observed))
    inverse = cho_solve(chol, np.eye(6))
    g = inverse - inverse @ observed @ inverse
    g = (g + g.T) / 2
    np.fill_diagonal(g, 0)  # The diagonal of sigma is constant.
    grad = np.empty_like(params)
    grad[:6] = (2 * g @ lam @ phi)[ROWS, FACTOR]
    # Differentiate the normalized Cholesky product as in the original fit.
    factor = np.array([[1., 0.], [params[6], 1.]])
    scale = np.sqrt(np.sum(factor**2, axis=1))
    dphi = lam.T @ g @ lam
    transformed = dphi / np.outer(scale, scale)
    transformed -= np.diag(np.sum(dphi * phi, axis=1) / scale**2)
    grad[6] = (2 * transformed @ factor)[1, 0]
    grad[7:] = 2 * g[PAIR + 3, PAIR]
    return value, grad


def starting_points(observed):
    """The original spectral start, uniform start and nine seeded perturbations."""
    lam = np.zeros((6, 2))
    for k in range(2):
        rows = ROWS[FACTOR == k]
        values, vectors = np.linalg.eigh(observed[np.ix_(rows, rows)])
        direction = vectors[:, -1] * np.sqrt(values[-1] - 1)
        lam[rows, k] = direction * np.sign(direction.sum())
    pinv = np.linalg.pinv(lam)
    cov = pinv @ observed @ pinv.T
    rho = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
    seed = np.r_[lam[ROWS, FACTOR], rho / np.sqrt(1 - rho**2), np.zeros(3)]
    yield seed
    yield np.r_[np.full(6, 1/6), np.zeros(4)]
    rng = np.random.default_rng(0)
    for _ in range(9):
        yield seed + rng.normal(0, .01, size=10)


def fit(data):
    observed = data.corr().to_numpy()
    runs = [
        minimize(objective, start, args=(observed,), method="L-BFGS-B", jac=True,
                 bounds=[(None, None)] * 7 + [(-.999999, .999999)] * 3,
                 options={"ftol": 1e-8, "gtol": 1e-5, "maxls": 50})
        for start in starting_points(observed)
    ]
    valid = [r for r in runs if r.success and np.max(np.abs(r.jac)) < .002 and r.fun < 1e12]
    if not valid:
        raise RuntimeError("No converged solution with a small gradient.")
    fit = min(valid, key=lambda r: r.fun)
    lam, phi, theta = matrices(fit.x)
    signs = np.sign(lam.sum(axis=0))
    lam *= signs
    phi *= np.outer(signs, signs)
    residual = observed - (lam @ phi @ lam.T + theta)
    srmr = np.sqrt(np.mean(residual[np.triu_indices(6)]**2))

    # Bartlett weights account for the full residual covariance matrix.
    z = (data - data.mean()) / data.std(ddof=1)
    weighted = np.linalg.solve(theta, lam)
    weights = np.linalg.solve(lam.T @ weighted, weighted.T)
    scores = pd.DataFrame(z.to_numpy() @ weights.T, index=data.index, columns=FACTORS)
    stats = {
        "countries": len(data),
        "factor_correlation": phi[0, 1],
        "score_correlation": scores.corr().iloc[0, 1],
        "srmr": srmr,
        "degrees_of_freedom": 15 - len(fit.x),
    }
    estimates = pd.DataFrame({
        "domain": DOMAINS,
        "familiarity_loading": lam[:3, 0],
        "favorability_loading": lam[3:, 1],
        "familiarity_residual_variance": theta.diagonal()[:3],
        "favorability_residual_variance": theta.diagonal()[3:],
        "residual_correlation": fit.x[7:] / np.sqrt(theta.diagonal()[:3] * theta.diagonal()[3:]),
    })
    return stats, estimates, scores


def reproduce(output):
    data = indicators(ROOT / "data/ratings.csv")
    stats, estimates, scores = fit(data)
    results = output / "results"
    results.mkdir(parents=True, exist_ok=True)
    (output / "figures").mkdir(parents=True, exist_ok=True)
    data.columns = ["_".join(col).lower() for col in data.columns]
    data.to_csv(results / "indicators.csv", float_format="%.8f")
    scores.to_csv(results / "country-scores.csv", float_format="%.8f")
    estimates.to_csv(results / "parameters.csv", index=False, float_format="%.8f")
    summary = json.dumps(stats, indent=2, allow_nan=False)
    (results / "fit.json").write_text(summary + "\n", encoding="utf-8")
    save_figure(scores, output / "figures/country-scores.png", stats["factor_correlation"])
    print(summary)


if __name__ == "__main__":
    reproduce(ROOT)
