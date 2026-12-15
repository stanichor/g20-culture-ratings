"""Regenerate the published analysis without overwriting the reference files."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from analysis import ROOT, reproduce


def verify(output):
    reproduce(output)
    results = output / "results"
    stats = json.loads((results / "fit.json").read_text())
    reference = json.loads((ROOT / "results/fit.json").read_text())
    for key, value in reference.items():
        np.testing.assert_allclose(stats[key], value, atol=2e-4, rtol=0, err_msg=key)
    np.testing.assert_allclose(stats["factor_correlation"], 0.82837431, atol=2e-4)
    np.testing.assert_allclose(stats["score_correlation"], 0.80149903, atol=2e-4)

    for name in ("indicators.csv", "parameters.csv", "country-scores.csv"):
        expected = pd.read_csv(ROOT / "results" / name)
        actual = pd.read_csv(results / name)
        pd.testing.assert_frame_equal(
            actual, expected, check_exact=False, rtol=0,
            atol=1e-8 if name == "indicators.csv" else 2e-4,
        )
    print("Numerical checks passed.")
    png = (output / "figures/country-scores.png").read_bytes()
    published = "ca1446c59143fba40b47abfe33d431b0aec94abb45de3a85ab84aa0c486ed5af"
    if hashlib.sha256(png).hexdigest() == published:
        print("PNG matches the published figure byte for byte.")
    else:
        print("PNG differs from the published file. Inspect the regenerated figure.")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        verify(Path(directory))
