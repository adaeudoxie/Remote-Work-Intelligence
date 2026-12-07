# Remote Work Intelligence Dashboard

AnalystLab Africa Experience Lab, Week 7, Track A: Data Analytics. Prepared by Favour EuDoxie.

An interactive Power BI dashboard on remote-working participation, preferences, self-reported productivity, barriers and employer policy, built from the 2020 and 2021 Remote Working Surveys.

## Business problem

Organisations need to know how much remote work employees want, what gets in the way, and how policy should be set. Preferences and experiences differ by industry, occupation and household, and the two survey years asked different questions over different periods. Without careful preparation, it is easy to compare the wrong things or report blanks as negative answers.

**Users:** HR teams, workplace strategy consultants and people managers.

**Decisions supported:** how much remote or hybrid work to offer, which barriers to fix first, where policy should differ by role or industry, and how to support managers of remote teams.

## Success criteria

| Criterion | Status |
|---|---|
| Every key figure matches an independent recalculation from the raw files | 14 of 14 checks pass |
| Every dashboard KPI matches Python | Pass |
| Percentages use only respondents who answered the question | Pass |
| All 5 required dashboard pages built with year and respondent filters | Pass |
| At least 5 findings and 3 recommendations, each tied to evidence | 8 findings, 5 recommendations |

## Project structure

```
Remote-Work-Intelligence/
├── data/
│   ├── raw/                            original survey files, unchanged
│   └── processed/                      tables loaded by Power BI
├── scripts/
│   ├── prepare_data.py                 cleaning and table build
│   └── validate_data.py                independent checks against the raw files
├── dashboard/
│   ├── 01 - Overview.jpg … 05 - Policies.jpg   page screenshots
│   └── Remote Work Intelligence.pdf    PDF export of all 5 pages
├── docs/
│   ├── data_quality_assessment.md
│   ├── kpi_definitions.md
│   ├── validation.md
│   └── executive_summary.md
├── Remote Work Intelligence.pbix       Power BI dashboard
├── requirements.txt
└── README.md
```

## How to run

1. Clone the repository: `git clone https://github.com/adaeudoxie/Remote-Work-Intelligence.git`
2. Install Python 3.10 or later, then `pip install -r requirements.txt`.
3. From the project folder, run `python scripts/prepare_data.py`. This writes the five tables to `data/processed/`.
4. Run `python scripts/validate_data.py`. All checks should print PASS.
5. Open `Remote Work Intelligence.pbix` in Power BI Desktop. The data source points to the folder it was built in, so on a new computer go to Transform data → Edit parameters and set `ProjectFolder` to the full path of `data/processed/`, ending with a backslash. Then click Refresh.

## Data model

| Table | Grain | Rows |
|---|---|---|
| Respondents | One row per survey response | 3,019 |
| Statements | One row per respondent per agree/likely statement | 44,436 |
| Time Allocation | One row per respondent, setting and activity | 27,176 |
| Best Worst | One row per respondent and item for the best–worst questions | 46,350 |
| Barrier Change | One row per 2021 respondent and barrier | 24,192 |

Respondents filters the other four tables through `Respondent Key` (survey year plus Response ID). Response ID alone is not unique across years.

## Dashboard pages

1. **Overview:** respondents by year, remote participation, preference mix, industry and occupation.
2. **Preferences:** reported vs preferred remote time, unmet demand, preferences by industry, Metro/Regional and organisation size.
3. **Productivity:** self-reported productivity, organisational support, best and worst aspects, time allocation, wellbeing.
4. **Barriers:** 2020 most and least significant barriers, barrier scores by management role, 2021 barrier change, office-day barriers.
5. **Policies:** policy changes, hybrid frequency, attendance requirements, views on policy, manager views (2021 only).

Every page has Survey year, Metro/Regional, Industry and Organisation size slicers. Screenshots of all five pages are in `dashboard/`, and `Remote Work Intelligence.pdf` has the full report.

![Overview page](dashboard/01%20-%20Overview.jpg)

![Barriers page](dashboard/04%20-%20Barriers.jpg)

## Methodology

1. Inspected both files: structure, question wording, reference periods, missing values, duplicate IDs and inconsistent labels.
2. Standardised labels across years and converted answer categories to numbers where an average makes sense.
3. Reshaped the data into five tables so each measure has the right denominator.
4. Built DAX measures that count only respondents who answered each question.
5. Checked key figures with an independent script and compared every dashboard KPI with Python.

See `docs/data_quality_assessment.md` for every cleaning decision and `docs/validation.md` for the checks.

## Assumptions

- "Less than 10% of my time" is treated as 5%. "Rarely or never" and "I would prefer not to work remotely" are 0%.
- A productivity answer of "50% more (or more)" is treated as +50%, and "50% less (or worse)" as −50%.
- Agree, or likely, means a score of 4 or 5 on a 5-point scale.
- Birth years before 1930 are treated as entry errors.
- A time-allocation day is excluded if any value is negative or above 24, or the day adds up to more than 24 hours.

## Limitations

- The two files are separate samples, not the same people.
- Remote-time questions cover different periods in each year.
- Productivity is self-reported, not measured output.
- Some questions were asked of a subgroup only. Their percentages describe that subgroup.
- No sampling information is available, so results are not nationally representative.
- Findings show associations, not causes.

## Tools

Python (pandas, NumPy) and Power BI Desktop (Power Query, DAX).

Claude (Anthropic) was used as an AI assistant for parts of the work, including drafting code, building the dashboard layout and drafting documentation. All figures were checked against the source data.
