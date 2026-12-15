# Survey data

[ratings.csv](ratings.csv) records the rounded percentages used for the post. The source is Pew Research Center's [September 14–20, 2026 survey of U.S. adults](https://www.pewresearch.org/global/2026/12/07/americans-like-other-countries-food-athletes-and-music-more-than-their-politics/).

See the [questionnaire](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/12/pg_2026.12.07_soft-power_questionnaire.pdf) for the prompts and assignment rules. All 54 rows were checked against the [detailed topline](https://www.pewresearch.org/wp-content/uploads/sites/20/2026/12/pg_2026.12.07_soft-power_topline.pdf), including percentages too small to have numeric labels in the charts.

| Domain | Topline item | PDF pages | Meaning of no_opinion |
| --- | --- | --- | --- |
| [Athletes](https://www.pewresearch.org/chart/how-americans-rate-athletes-in-g20-countries/) | SOFTSPRT | 9–10 | Insufficient knowledge |
| [Music](https://www.pewresearch.org/chart/how-americans-rate-music-from-g20-countries/) | SOFTMUS | 4–5 | Insufficient exposure to the music |
| [Food](https://www.pewresearch.org/chart/how-americans-rate-food-from-g20-countries/) | SOFTFOOD | 5–7 | Has not tried the food |

Each row represents one country and domain. The four numeric columns are whole percentages of adults asked about that country. The analysis uses only `positive`, `neutral` and `negative`. The fourth column preserves Pew's explicit unfamiliarity response for reference. Pew reports skipped answers separately in the topline. These are excluded from the analysis and the CSV.

For example, Canada's athlete ratings are 42% positive, 23% neutral and 3% negative. Familiarity is 68% and favorability is 100 × 42 / 68 = 61.76%. Subtracting the 31% unfamiliar from 100 would give 69% instead. Rounding and skipped questions mean that these calculations can differ.
