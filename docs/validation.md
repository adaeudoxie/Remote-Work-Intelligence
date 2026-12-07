# Validation

## 1. Independent checks (Python)

`scripts/validate_data.py` recalculates key figures straight from the raw CSV files, using different code from the cleaning script, and compares them with the processed tables. Run it with `python scripts/validate_data.py`. It stops with an error if any check fails.

| Check | Raw data | Processed data | Result |
|---|---|---|---|
| Respondents 2020 | 1,507 | 1,507 | Pass |
| Respondents 2021 | 1,512 | 1,512 | Pass |
| Respondents total | 3,019 | 3,019 | Pass |
| More productive % 2020 | 53.48 | 53.48 | Pass |
| More productive % 2021 | 63.89 | 63.89 | Pass |
| Preferred time after COVID-19, answered 2020 | 1,371 | 1,371 | Pass |
| Prefer 100% remote, 2020 (answered only) | 12.11 | 12.11 | Pass |
| Employer updated policy % 2021 | 72.95 | 72.95 | Pass |
| Hybrid frequency answered 2021 | 921 | 921 | Pass |
| Managers agree remote work helps retention % | 68.40 | 68.40 | Pass |
| Manager statement denominator | 595 | 595 | Pass |
| Would recommend remote working % 2020 | 75.27 | 75.27 | Pass |
| Remote-day commuting hours 2020 | 0.64 | 0.64 | Pass |
| Feeling isolated picked as most significant, 2020 | 1,561 | 1,561 | Pass |

## 2. Dashboard against Python

Values read from the dashboard compared with the same calculation in Python.

| KPI | Selection | Python | Dashboard | Result |
|---|---|---|---|---|
| Survey respondents | All | 3,019 | 3,019 | Pass |
| Remote participation % | All | 94.1% | 94.1% | Pass |
| Prefer half or more % | All | 61.1% | 61.1% | Pass |
| More productive % | All | 58.7% | 58.7% | Pass |
| Avg remote time, recent | All | 58.0% | 58.0% | Pass |
| Avg preferred time, recent | All | 59.8% | 59.8% | Pass |
| Avg preferred after COVID-19 | All | 51.5% | 51.5% | Pass |
| Wanted more remote % | All | 29.9% | 29.9% | Pass |
| Less productive % | All | 15.9% | 15.9% | Pass |
| Avg reported change | All | +15.2% | +15.2% | Pass |
| Found collaboration easy % | All | 73.5% | 73.5% | Pass |
| Employer updated policy % | All | 72.9% | 72.9% | Pass |
| Worked hybrid days % | All | 60.9% | 60.9% | Pass |
| Workplace attendance required % | All | 50.4% | 50.4% | Pass |
| Positive about the policy % | All | 69.5% | 69.5% | Pass |
| Survey respondents | 2020 | 1,507 | 1,507 | Pass |
| Remote participation % | 2020 | 97.9% | 97.9% | Pass |
| More productive % | 2020 | 53.5% | 53.5% | Pass |
| Survey respondents | 2021 | 1,512 | 1,512 | Pass |
| Remote participation % | 2021 | 90.3% | 90.3% | Pass |
| More productive % | 2021 | 63.9% | 63.9% | Pass |

## 3. Denominators and missing values

- Every percentage counts only respondents who answered that question. Blanks are excluded, not counted as "No" or "Disagree".
- Empty cells in the processed CSV files load as blanks in Power BI. Before this was set, the 2021-only KPIs used all 3,019 respondents as the base (for example, policy updated showed 36.5% instead of 72.9%). This was found during testing and fixed.
- Distribution charts filter out blank categories, so 2020 respondents do not appear as a blank bar on 2021-only charts.
- Best–worst rates divide by the number of times an item was shown, not by respondents, because each item appeared in several sets.

## 4. Question wording and reference periods

| Measure | 2020 survey | 2021 survey |
|---|---|---|
| Remote time, earlier period | "How much of your time did you spend remote working last year?" (2019) | "...in the last quarter of last year?" (Oct–Dec 2020) |
| Remote time, recent period | "...in the last 3 months?" | "...this year?" (2021 to date) |
| Preferred time after COVID-19 | "Going forward, how much of your time would you prefer to work remotely?" | Same, with "work time" and a note that one day a week equals 20% |
| Organisational support statements | "Thinking about remote working in the last 3 months" | "Thinking about remote working in the last 6 months" |
| Post-COVID outlook | Agree scale | Likely scale |
| Time allocation | 4 activities | 4 activities plus sleep, "should add to 24 hours" |
| Barriers | Pick most and least significant from sets of 6 | Improved or worsened over the past 6 months |

The dashboard labels the reference period on every chart where it matters, and never puts two different periods on the same axis as if they were the same measure.

## 5. Dashboard testing

| Test | Result |
|---|---|
| All 5 pages open and every visual loads | Pass |
| Page buttons go to the right page | Pass |
| Year slicer changes every KPI and chart | Pass |
| Slicers stay in sync across pages | Pass. Selecting 2020 on Overview set Preferences to 66.7%, 64.3%, 51.1% and 25.1%, matching Python |
| 2021-only charts show no 2020 rows | Pass |
| No visual shows an error or a "(Blank)" category | Pass |
| Labels readable without truncation of key text | Pass after shortening statement and barrier labels |
