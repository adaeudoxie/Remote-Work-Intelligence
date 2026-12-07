# Data Quality Assessment

## Source files

| File | Survey | Records | Columns | Duplicate Response IDs |
|---|---|---|---|---|
| `2020_rws.csv` | Remote Working Survey 2020 | 1,507 | 73 | 0 |
| `2021_rws.csv` | Remote Working Survey 2021 | 1,512 | 109 | 0 |

Response IDs are unique within each file. They are not a shared employee ID. The two files are separate samples, not a panel, so no respondent is matched across years.

## Comparable and year-specific questions

| Topic | 2020 | 2021 | Comparable? |
|---|---|---|---|
| Demographics, industry, occupation, organisation size, household, tenure, Metro/Regional | Yes | Yes | Yes, after standardising labels |
| Remote time, earlier period | 2019 ("last year") | Oct–Dec 2020 | No. Different periods |
| Remote time, recent period | Last 3 months (mid-2020) | So far in 2021 | No. Shown side by side, labelled |
| Preferred remote time after COVID-19 | Yes | Yes | Yes |
| Self-reported productivity | Yes | Yes | Yes |
| Organisational support statements (5) | Last 3 months | Last 6 months | Wording matches, period differs |
| Post-COVID outlook statements (3) | Agree scale | Likely scale | Same statements, different scale |
| Time allocation | 4 activities | 4 activities + sleep | Yes for the 4 shared activities |
| Barriers | Most/least significant from sets of 6 | Improved or worsened in past 6 months | No |
| Best and worst aspects of remote work | Yes | No | 2020 only |
| Employer policy, hybrid work, pay cut, wellbeing, managing remote staff | No | Yes | 2021 only |

## Missing values

| Field | Missing | Reason | Treatment |
|---|---|---|---|
| 2020 manages people, preferred time after COVID-19 | 136 | Same 136 respondents skipped both | Excluded from those measures |
| 2020 organisational support (2019 period) | 250 | Not asked of everyone | Excluded from % agree |
| 2020 organisational support (last 3 months) | 31 | Not answered | Excluded from % agree |
| 2021 hybrid frequency and preferred frequency | 591 | Only asked of those who worked hybrid days | Base is 921 |
| 2021 required workplace time | 750 | Only asked where the employer requires attendance | Base is 762 |
| 2021 biggest pay cut accepted | 1,027 | Only asked of those open to a pay cut | Base is 485 |
| 2021 office-day barriers | 616 | Only asked of those who worked at the workplace with remote colleagues | Base is 896 |
| 2021 manager questions | 815–917 | Only asked of managers | Base is 697 managers, 595 for statements |
| 2021 time allocation | 3–24 per activity | Not answered | Day excluded from averages |

Blank responses are never counted as negative. Every percentage uses only the people who were asked and answered.

## Issues found and fixed

| Issue | Rows | Fix |
|---|---|---|
| Column names in 2021 have trailing spaces | All | Columns matched by text, not exact name |
| Occupation labels differ ("Sales" vs "Sales workers"); 2021 includes a sub-group | All | Mapped to the 8 major groups |
| Industry labels differ ("Financial and Insurance Services" in 2020, "Financial and Insurance" in 2021) | All | " Services" suffix removed, except "Other Services" |
| Organisation size: "I am the only employee" (2020) vs "I am a sole trader/owner-operator" (2021) | 113 | Both mapped to "Sole employee or owner" |
| Gender: "Rather not say", "I would rather not say", "Other" | 6 | Grouped as "Not stated" |
| Extra spaces in some answers ("One  parent family") | Several | Spaces collapsed |
| Birth year 1900 | 2 | Treated as invalid, age group left blank |
| Time allocation: negative value, single value above 24, or day total above 24 | 81 respondent-days | Day excluded from hour averages |
| 2020 barrier header lists "Lack of motivation" twice in 4 of the 10 sets | 4 sets | One option in those sets can't be identified. Scores use the options that can be |
| 2021 outlook statements use a likely scale instead of agree | 3 statements | Scored 1–5 the same way and labelled |
| Pay cut accepted is stored as a fraction (0.1 = 10%) | 485 | Multiplied by 100 |

## Transformations

| Transformation | Why |
|---|---|
| Remote-time categories turned into a percentage ("Rarely or never" = 0, "Less than 10%" = 5, "50% - about half" = 50) | Allows averages and comparisons. 5% for "less than 10%" is an assumption |
| Preference groups: No remote work, Under half, About half, Most, All | Easier to read than 12 categories |
| "Wants more remote" = preferred recent time above actual recent time | Measures unmet demand in the same period |
| Productivity categories turned into a signed % (-50 to +50) and grouped as Less, About the same, More | Allows an average and a simple split |
| Agreement and likelihood scored 1–5; 4 or 5 counted as positive | Standard top-two-box measure |
| Barriers and aspects (best–worst format) counted per item: times shown, times picked most, times picked least | Each item was shown 4 times (barriers) or 3 times (aspects), so rates must use times shown, not respondents |
| Age group from birth year and survey year | Avoids storing exact birth year |
| Survey-year key added to every row (`2020-<ID>`) | Response IDs are only unique within a year |

## Privacy

Birth year, detailed industry and detailed occupation are not carried into the processed tables. Only grouped demographics are used.
