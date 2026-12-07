"""Clean the 2020 and 2021 Remote Working Surveys and build the tables used by the dashboard."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

LIKERT = {
    "Strongly disagree": 1, "Somewhat disagree": 2, "Neither agree nor disagree": 3,
    "Somewhat agree": 4, "Strongly agree": 5,
}
LIKELY = {
    "Very unlikely": 1, "Somewhat unlikely": 2, "Neither unlikely or likely": 3,
    "Somewhat likely": 4, "Very likely": 5,
}
SENTIMENT = {
    "Strongly negative": 1, "Somewhat negative": 2, "Neither positive nor negative": 3,
    "Somewhat positive": 4, "Strongly positive": 5,
}
PREFERENCE_ORDER = {"No remote work": 1, "Under half": 2, "About half": 3, "Most": 4, "All": 5}
PRODUCTIVITY_ORDER = {"Less productive": 1, "About the same": 2, "More productive": 3}
OCCUPATION = {
    "Clerical and administrative": "Clerical and administrative workers",
    "Community and personal service": "Community and personal service workers",
    "Sales": "Sales workers",
    "Technicians and trades": "Technicians and trades workers",
}
ORG_SIZE = {
    "I am the only employee": "Sole employee or owner",
    "I am a sole trader/owner-operator": "Sole employee or owner",
    "Between 1 and 4": "1 to 4",
    "Between 5 and 19": "5 to 19",
    "Between 20 and 199": "20 to 199",
    "More than 200": "More than 200",
}
GENDER = {"Rather not say": "Not stated", "I would rather not say": "Not stated", "Other": "Not stated"}
SHORT_LABELS = {
    "My organisation encouraged people to work remotely": "Organisation encouraged it",
    "My organisation was well prepared for me to work remotely": "Organisation well prepared",
    "It was common for people in my organisation to work remotely": "Common in my organisation",
    "It was easy to get permission to work remotely": "Easy to get permission",
    "I could easily collaborate with colleagues when working remotely": "Easy to collaborate",
    "I would recommend remote working to others": "Would recommend it",
    "Working remotely reduces my chances of promotion": "Hurts promotion chances",
    "I take more regular breaks while working remotely": "Take more regular breaks",
    "My employer would encourage more remote working": "Employer will encourage more",
    "My employer would make changes to support remote working": "Employer will support it",
    "I would have more choice about whether I work remotely": "I will have more choice",
    "My employer’s remote working policy suits me": "Policy suits me",
    "I get to choose how much work I do remotely": "I choose how much",
    "I choose which days I work remotely": "I choose which days",
    "My direct manager has discretion to allow or deny remote work": "Manager has discretion",
    "On days when I work remotely I feel better": "Feel better on remote days",
    "On days when I work remotely I am more active": "More active on remote days",
    "I feel better on days when I see my colleagues in person": "Feel better seeing colleagues",
    "I have discretion to offer or deny remote work to employees I manage": "I have discretion",
    "Offering remote work helps me retain employees": "Helps retention",
    "Offering remote work helps me to recruit employees": "Helps recruitment",
    "My team works well together when they work remotely": "Team works well remotely",
    "I find it easy to manage employees remotely": "Easy to manage remotely",
    "I find it easy to manage poor performers remotely": "Easy to manage poor performers",
    "I feel well-prepared to manage employees remotely": "Well prepared to manage",
    "Managing people remotely makes me more focused on results": "More focused on results",
    "I find it easy to contact my employees when they work remotely": "Easy to contact staff",
}
ITEM_LABELS = {
    "Connectivity (internet connection)": "Connectivity",
    "Feeling left out and/or isolated": "Feeling isolated",
    "IT equipment (computer, printer, etc.)": "IT equipment",
    "IT equipment (computer or printer)": "IT equipment",
    "I have tasks that can't be done remotely": "Tasks that can't be done remotely",
    "Management discourages remote working": "Management discourages it",
    "My organisation's software and systems": "Organisation's software and systems",
    "My caring responsibilities": "Caring responsibilities",
    "My health and safety when working remotely": "Health and safety",
    "Difficulty collaborating with remote colleagues": "Collaborating with remote colleagues",
    "Lack of appropriate work and meeting spaces": "Lack of work and meeting spaces",
    "Connectivity/internet issues": "Connectivity",
}
CHANGE_ORDER = [
    "Significantly worsened", "Somewhat worsened", "Stayed about the same",
    "Somewhat improved", "Significantly improved", "Not a barrier for me",
]


def tidy(text):
    """Trim and collapse repeated spaces in a response."""
    if pd.isna(text):
        return np.nan
    return " ".join(str(text).split())


def find(df, *parts):
    """Return the single column whose name contains every part."""
    hits = [c for c in df.columns if all(p in c for p in parts)]
    if len(hits) != 1:
        raise KeyError(f"{parts} matched {len(hits)} columns")
    return hits[0]


def pct(text):
    """Convert a remote-time category to a percentage of work time."""
    text = tidy(text)
    if pd.isna(text):
        return np.nan
    if text.startswith(("Rarely or never", "I would not", "I would prefer not")):
        return 0.0
    if text.startswith("Less than 10%"):
        return 5.0
    return float(text.split("%")[0])


def pct_group(value):
    if pd.isna(value):
        return np.nan
    if value == 0:
        return "No remote work"
    if value < 50:
        return "Under half"
    if value == 50:
        return "About half"
    if value < 100:
        return "Most"
    return "All"


def productivity(text):
    """Convert a productivity category to a signed percentage change."""
    text = tidy(text)
    if pd.isna(text):
        return np.nan
    if "about same" in text:
        return 0.0
    value = float(text.split("%")[0].split("I’m ")[-1])
    return value if "more productive" in text else -value


def productivity_group(value):
    if pd.isna(value):
        return np.nan
    return "More productive" if value > 0 else "Less productive" if value < 0 else "About the same"


def age_group(birth_year, survey_year):
    if pd.isna(birth_year) or birth_year < 1930:
        return np.nan
    age = survey_year - birth_year
    for limit, label in [(25, "Under 25"), (35, "25 to 34"), (45, "35 to 44"), (55, "45 to 54")]:
        if age < limit:
            return label
    return "55 and over"


def common_fields(df, year, cols):
    out = pd.DataFrame({
        "respondent_key": f"{year}-" + df["Response ID"].astype(str),
        "survey_year": year,
        "response_id": df["Response ID"],
        "age_group": [age_group(b, year) for b in df[cols["birth"]]],
        "gender": df[cols["gender"]].map(tidy).replace(GENDER),
        "industry": df[cols["industry"]].map(tidy),
        "occupation": df[cols["occupation"]].map(tidy).str.split(" - ").str[0].replace(OCCUPATION),
        "org_size": df[cols["size"]].map(tidy).map(ORG_SIZE),
        "household": df[cols["household"]].map(tidy),
        "job_tenure": df[cols["tenure"]].map(tidy),
        "region": df[cols["region"]].map(tidy),
        "manages_people": df[cols["manages"]].map(tidy),
    })
    out["industry"] = out["industry"].str.replace(r" Services$", "", regex=True).replace({"Other": "Other Services"})
    out["remote_earlier_pct"] = df[cols["earlier"]].map(pct)
    out["preferred_earlier_pct"] = df[cols["earlier_pref"]].map(pct)
    out["remote_recent_pct"] = df[cols["recent"]].map(pct)
    out["preferred_recent_pct"] = df[cols["recent_pref"]].map(pct)
    out["future_preference_pct"] = df[cols["future"]].map(pct)
    out["future_preference_group"] = out["future_preference_pct"].map(pct_group)
    gap = out["preferred_recent_pct"] - out["remote_recent_pct"]
    out["wants_more_remote"] = pd.Series(np.select([gap > 0, gap < 0, gap == 0], ["More", "Less", "Same"], ""),
                                         index=out.index).replace("", np.nan)
    out["productivity_change_pct"] = df[cols["productivity"]].map(productivity)
    out["productivity_group"] = out["productivity_change_pct"].map(productivity_group)
    out["future_preference_order"] = out["future_preference_group"].map(PREFERENCE_ORDER)
    out["productivity_order"] = out["productivity_group"].map(PRODUCTIVITY_ORDER)
    return out


def prepare_respondents(s20, s21):
    r20 = common_fields(s20, 2020, {
        "birth": "What year were you born?",
        "gender": "What is your gender?",
        "industry": "Which of the following best describes your industry?",
        "occupation": "Which of the following best describes your current occupation?",
        "size": "How many people are currently employed by your organisation?",
        "household": "Which of the following best describes your household?",
        "tenure": "How long have you been in your current job?",
        "region": "Metro / Regional",
        "manages": "Do you manage people as part of your current occupation?",
        "earlier": find(s20, "spend remote working last year"),
        "earlier_pref": find(s20, "preferred to work remotely last year"),
        "recent": find(s20, "spend remote working in the last 3 months"),
        "recent_pref": find(s20, "preferred to work remotely in the last 3 months"),
        "future": find(s20, "Going forward"),
        "productivity": find(s20, "how productive are you"),
    })
    r21 = common_fields(s21, 2021, {
        "birth": find(s21, "What year were you born?"),
        "gender": find(s21, "What is your gender?"),
        "industry": find(s21, "describes your industry?"),
        "occupation": find(s21, "describes your current occupation?"),
        "size": find(s21, "How many people are currently employed"),
        "household": find(s21, "describes your household?"),
        "tenure": find(s21, "How long have you been in your current job?"),
        "region": "Metro or Regional",
        "manages": find(s21, "Do you manage people"),
        "earlier": find(s21, "spend working remotely in the last quarter"),
        "earlier_pref": find(s21, "preferred to work remotely during the last quarter"),
        "recent": find(s21, "spent working remotely this year"),
        "recent_pref": find(s21, "preferred to work remotely so far this year"),
        "future": find(s21, "Going forward"),
        "productivity": find(s21, "how productive are you"),
    })
    hybrid = {
        "policy_updated": find(s21, "changed or updated their policy"),
        "hybrid_in_past_6_months": find(s21, "part of your day remotely"),
        "hybrid_frequency_pct": "How often do you work this way?  ",
        "hybrid_preferred_pct": "How often would you like to work this way?  ",
        "attendance_required": find(s21, "must be at the employer’s workplace"),
        "attendance_required_pct": find(s21, "policy require you to be at their workplace"),
        "policy_feeling": find(s21, "How do you feel about your employer’s remote working policy"),
        "employer_impact": find(s21, "positive or a negative for your employer"),
        "most_supportive": find(s21, "most supportive of remote working"),
        "pay_cut_interest": find(s21, "negotiating a pay cut"),
        "pay_cut_max_pct": find(s21, "biggest pay cut"),
        "managed_staff_work_remotely": find(s21, "Do employees you manage ever work remotely"),
        "managed_staff_productivity_pct": find(s21, "productivity of the employees you manage"),
    }
    for name, col in hybrid.items():
        if name.endswith("_pct") and name.startswith(("hybrid", "attendance")):
            r21[name] = s21[col].map(pct)
        elif name == "pay_cut_max_pct":
            r21[name] = s21[col] * 100
        elif name == "managed_staff_productivity_pct":
            r21[name] = s21[col].map(productivity)
        else:
            r21[name] = s21[col].map(tidy)
    hybrid_gap = r21["hybrid_preferred_pct"] - r21["hybrid_frequency_pct"]
    r21["hybrid_preference_gap"] = pd.Series(
        np.select([hybrid_gap > 0, hybrid_gap < 0, hybrid_gap == 0], ["More", "Less", "Same"], ""), index=r21.index
    ).replace("", np.nan)
    r21["policy_feeling"] = r21["policy_feeling"].str.capitalize()
    r21["employer_impact"] = r21["employer_impact"].str.capitalize()
    r21["policy_feeling_order"] = r21["policy_feeling"].map(SENTIMENT)
    r21["employer_impact_order"] = r21["employer_impact"].map(SENTIMENT)
    r21["most_supportive"] = r21["most_supportive"].replace({"My direct manger(s)": "Direct manager(s)"})
    return pd.concat([r20, r21], ignore_index=True)


def statement_rows(df, year, key, columns, theme, period):
    rows = []
    for col in columns:
        statement = tidy(col.rsplit(" - ", 1)[1])
        values = df[col].map(tidy)
        rows.append(pd.DataFrame({
            "respondent_key": key, "survey_year": year, "theme": theme, "period": period,
            "statement": statement, "response": values,
        }))
    return rows


def prepare_statements(s20, s21):
    k20 = "2020-" + s20["Response ID"].astype(str)
    k21 = "2021-" + s21["Response ID"].astype(str)
    support20 = [c for c in s20.columns if c.startswith("Thinking about remote working in the last 3 months")]
    support21 = [c for c in s21.columns if c.startswith("Thinking about remote working in the last 6 months")]
    outlook20 = [c for c in s20.columns if c.startswith("Imagine that COVID-19 is cured or eradicated.  How likely")]
    outlook21 = [c for c in s21.columns if "How likely would you consider" in c]
    policy21 = [c for c in s21.columns if c.startswith("Thinking about your employer’s policy on remote working, how strongly")]
    wellbeing21 = [c for c in s21.columns if c.startswith("How strongly do you agree or disagree with the following statements?   - ")]
    manager21 = [c for c in s21.columns if c.startswith("How strongly do you agree or disagree with the following statements?    - ")]
    parts = (
        statement_rows(s20, 2020, k20, support20, "Remote work experience", "Last 3 months (2020)")
        + statement_rows(s21, 2021, k21, support21, "Remote work experience", "Last 6 months (2021)")
        + statement_rows(s20, 2020, k20, outlook20, "Post-COVID outlook", "After COVID-19")
        + statement_rows(s21, 2021, k21, outlook21, "Post-COVID outlook", "After COVID-19")
        + statement_rows(s21, 2021, k21, policy21, "Employer policy", "Current policy (2021)")
        + statement_rows(s21, 2021, k21, wellbeing21, "Wellbeing", "2021")
        + statement_rows(s21, 2021, k21, manager21, "Managing remote staff", "2021")
    )
    out = pd.concat(parts, ignore_index=True).dropna(subset=["response"])
    out["statement"] = out["statement"].str.replace(r" \(e\.g\..*\)$", "", regex=True)
    out["short_label"] = out["statement"].map(SHORT_LABELS)
    if out["short_label"].isna().any():
        raise ValueError("Statement without a short label")
    out["score"] = out["response"].map(LIKERT).fillna(out["response"].map(LIKELY))
    if out["score"].isna().any():
        raise ValueError("Unmapped statement responses")
    out["positive"] = (out["score"] >= 4).astype(int)
    return out


def prepare_time(s20, s21):
    blocks = [
        (s20, 2020, "Workplace day", [c for c in s20.columns if c.startswith("On a day when you attend")]),
        (s20, 2020, "Remote day", [c for c in s20.columns if c.startswith("On a day when you do remote work")]),
        (s21, 2021, "Workplace day", [c for c in s21.columns if "On a day when you attend" in c]),
        (s21, 2021, "Remote day", [c for c in s21.columns if "On a day when you work remotely" in c]),
    ]
    rows = []
    for df, year, setting, cols in blocks:
        hours = df[cols].copy()
        hours.columns = [tidy(c.rsplit(" - ", 1)[1]) for c in cols]
        invalid = (hours < 0).any(axis=1) | (hours > 24).any(axis=1) | (hours.sum(axis=1) > 24) | hours.isna().any(axis=1)
        hours.insert(0, "respondent_key", f"{year}-" + df["Response ID"].astype(str))
        long = hours.melt(id_vars="respondent_key", var_name="activity", value_name="hours")
        long["valid_day"] = long["respondent_key"].map(dict(zip(hours["respondent_key"], ~invalid))).astype(int)
        long.insert(1, "survey_year", year)
        long.insert(2, "setting", setting)
        rows.append(long)
    out = pd.concat(rows, ignore_index=True)
    out["comparable"] = (out["activity"] != "Sleep").astype(int)
    return out


def best_worst_rows(df, year, key, topic, most_prefix, least_prefix):
    """Count how often each item was picked as most and least important, and how often it was shown."""
    most_cols = [c for c in df.columns if c.startswith(most_prefix)]
    least_cols = [c for c in df.columns if c.startswith(least_prefix)]
    items = sorted({tidy(i) for c in most_cols for i in c.split(" - ", 1)[1].split(" ; ")})
    counts = {i: {"most": np.zeros(len(df)), "least": np.zeros(len(df)), "shown": np.zeros(len(df))} for i in items}
    for most, least in zip(most_cols, least_cols):
        shown = sorted({tidy(i) for i in most.split(" - ", 1)[1].split(" ; ")})
        answered = df[most].notna().to_numpy()
        for item in shown:
            counts[item]["shown"] += answered
            counts[item]["most"] += (df[most].map(tidy) == item).to_numpy()
            counts[item]["least"] += (df[least].map(tidy) == item).to_numpy()
    rows = [pd.DataFrame({
        "respondent_key": key, "survey_year": year, "topic": topic, "item": item,
        "times_shown": c["shown"].astype(int), "most_count": c["most"].astype(int), "least_count": c["least"].astype(int),
    }) for item, c in counts.items()]
    out = pd.concat(rows, ignore_index=True)
    out["item"] = out["item"].str.replace(r" \(e\.g\..*\)$", "", regex=True).replace(ITEM_LABELS)
    return out[out["times_shown"] > 0]


def prepare_best_worst(s20, s21):
    k20 = "2020-" + s20["Response ID"].astype(str)
    k21 = "2021-" + s21["Response ID"].astype(str)
    return pd.concat([
        best_worst_rows(s20, 2020, k20, "Remote working barrier",
                        "From the following, please select the most significant",
                        "From the following, please select the least significant"),
        best_worst_rows(s20, 2020, k20, "Aspect of remote working",
                        "Compare remote working to working at your employer’s workplace. Select the best",
                        "Compare remote working to working at your employer’s workplace. Select the worst"),
        best_worst_rows(s21, 2021, k21, "Barrier on hybrid office days",
                        "Think about when you worked at your employer’s workplace and some of your colleagues were working remotely. What were the biggest",
                        "Think about when you worked at your employer’s workplace and some of your colleagues were working remotely. What were the smallest"),
    ], ignore_index=True)


def prepare_barrier_change(s21):
    cols = [c for c in s21.columns if c.startswith("Have the following barriers")]
    out = pd.concat([pd.DataFrame({
        "respondent_key": "2021-" + s21["Response ID"].astype(str),
        "barrier": tidy(c.rsplit(" - ", 1)[1]),
        "response": s21[c].map(tidy),
    }) for c in cols], ignore_index=True)
    out["barrier"] = out["barrier"].replace(ITEM_LABELS).str.replace(r" \((e\.g\.|for example) .*\)$", "", regex=True)
    out["response_order"] = out["response"].map({r: i for i, r in enumerate(CHANGE_ORDER, 1)})
    return out


def main():
    s20 = pd.read_csv(RAW / "2020_rws.csv")
    s21 = pd.read_csv(RAW / "2021_rws.csv")
    for name, df in [("2020", s20), ("2021", s21)]:
        if df["Response ID"].duplicated().any():
            raise ValueError(f"Duplicate response IDs in {name}")
    OUT.mkdir(parents=True, exist_ok=True)
    tables = {
        "respondents": prepare_respondents(s20, s21),
        "statements": prepare_statements(s20, s21),
        "time_allocation": prepare_time(s20, s21),
        "best_worst": prepare_best_worst(s20, s21),
        "barrier_change": prepare_barrier_change(s21),
    }
    for name, table in tables.items():
        table.to_csv(OUT / f"{name}.csv", index=False)
        print(f"{name}: {len(table):,} rows")


if __name__ == "__main__":
    main()
