# How Americans Rate G20 Countries' Cultures

Replication files for [the December 8, 2026 post](https://stanichor.net/g20-cultures/). The analysis uses Pew Research Center's published percentages for 18 countries across three domains — athletes, music and food.

**The estimated correlation between familiarity and favorability is 0.8284**, which rounds to the 0.83 reported in the post. The correlation between the 18 pairs of points in the figure is 0.8015. The first number comes from the fitted factor correlation matrix. The points are estimates of each country's position on those factors, and their sample correlation need not equal the model parameter.

[Input data](data/ratings.csv) · [Country scores](results/country-scores.csv) · [Model parameters](results/parameters.csv) · [Fit statistics](results/fit.json)

![Familiarity and favorability scores for 18 countries. Mexico scores slightly above Canada on familiarity and below it on favorability. Saudi Arabia has the lowest favorability score.](figures/country-scores.png)

## Reproduce the post

Use Python 3.10 (tested with 3.10.11). From this directory, run

```sh
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python verify.py
```

Verification fits the model and draws the figure in a temporary directory. It checks the estimates against the supplied results and reports whether the PNG matches the original byte for byte. Small numerical differences across platforms and different font renderers can affect the PNG. The numerical checks allow an absolute difference of 0.0002 for fitted quantities.

To regenerate the files in `results/` and `figures/` in place, run

```sh
.venv/bin/python analysis.py
```

The analysis runs offline after installation. Only [the survey percentages](data/ratings.csv) are required as input. See the [data notes](data/README.md) for questionnaire wording, source tables and treatment of missing responses.

## From survey percentages to the figure

1. For each country and domain, add the percentages giving positive, neutral and negative ratings. This is the familiarity indicator. Divide the positive percentage by that sum and multiply by 100 for the favorability indicator. Neutral responses count in the denominator. See [the six indicators](results/indicators.csv).
2. Fit a two-factor confirmatory factor analysis to the correlation matrix of the six indicators. Each country has equal weight. The three familiarity indicators load on the first factor and the three favorability indicators on the second. Both factors have unit variance. Each pair drawn from the same survey question can have correlated residuals. Other residual covariances and cross-loadings are fixed at zero.
3. [The model code](analysis.py) minimizes the normal-theory maximum likelihood discrepancy with L-BFGS-B from 11 starting points. Fitted indicator variances are constrained to one, so each residual variance equals one minus its squared loading. The 15 distinct off-diagonal correlations identify six loadings, three residual covariances and one factor correlation, leaving five degrees of freedom. SRMR is 0.0684 using the upper triangle including the diagonal.
4. Standardize the indicators across countries using sample standard deviations. Compute Bartlett scores using the full residual covariance matrix. [The plotting code](plot.py) uses these scores for the points and fits the dotted line by ordinary least squares. Vertical lines show how far favorability falls above (teal) or below (orange) the fitted line. Bold labels mark absolute differences greater than 0.6 factor score units.

These are comparisons across countries. They do not establish whether more familiar individuals give more favorable ratings, or why people rate particular countries as they do.
