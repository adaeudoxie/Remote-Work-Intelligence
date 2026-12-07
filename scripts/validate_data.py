"""Recalculate key figures straight from the raw surveys and compare them with the processed tables."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"


def col(df, text):
    return next(c for c in df.columns if text in c)


def main():
    s20 = pd.read_csv(RAW / "2020_rws.csv")
    s21 = pd.read_csv(RAW / "2021_rws.csv")
    r = pd.read_csv(OUT / "respondents.csv")
    st = pd.read_csv(OUT / "statements.csv")
    t = pd.read_csv(OUT / "time_allocation.csv")
    bw = pd.read_csv(OUT / "best_worst.csv")
    by_year = r.groupby("survey_year")

    checks = []

    def check(name, raw_value, processed_value):
        ok = round(float(raw_value), 4) == round(float(processed_value), 4)
        checks.append((name, round(float(raw_value), 2), round(float(processed_value), 2), "PASS" if ok else "FAIL"))

    check("Respondents 2020", len(s20), (r.survey_year == 2020).sum())
    check("Respondents 2021", len(s21), (r.survey_year == 2021).sum())
    check("Respondents total", len(s20) + len(s21), len(r))

    for year, df in [(2020, s20), (2021, s21)]:
        raw = df[col(df, "how productive are you")].str.contains("more productive").mean() * 100
        check(f"More productive % {year}", raw, (by_year.get_group(year).productivity_group == "More productive").mean() * 100)

    future = s20[col(s20, "Going forward")]
    check("Future preference answered 2020", future.notna().sum(), by_year.get_group(2020).future_preference_pct.notna().sum())
    raw = future.dropna().str.startswith("100%").mean() * 100
    proc = by_year.get_group(2020).dropna(subset=["future_preference_pct"])
    check("Future preference All % 2020 (answered only)", raw, (proc.future_preference_group == "All").mean() * 100)

    policy = s21[col(s21, "changed or updated their policy")]
    check("Policy updated % 2021", (policy == "Yes").mean() * 100, (by_year.get_group(2021).policy_updated == "Yes").mean() * 100)

    hybrid = s21["How often do you work this way?  "]
    check("Hybrid frequency answered 2021", hybrid.notna().sum(), by_year.get_group(2021).hybrid_frequency_pct.notna().sum())

    managers = s21[col(s21, "Offering remote work helps me retain")]
    raw = managers.isin(["Somewhat agree", "Strongly agree"]).sum() / managers.notna().sum() * 100
    m = st[st.statement == "Offering remote work helps me retain employees"]
    check("Managers agree remote work helps retention %", raw, m.positive.mean() * 100)
    check("Manager statement denominator", managers.notna().sum(), len(m))

    support = s20[col(s20, "last 3 months, how strongly do you agree or disagree with the following statements? - I would recommend")]
    raw = support.isin(["Somewhat agree", "Strongly agree"]).sum() / support.notna().sum() * 100
    s = st[(st.survey_year == 2020) & (st.statement == "I would recommend remote working to others")]
    check("Would recommend remote working % 2020", raw, s.positive.mean() * 100)

    cols = [c for c in s20.columns if c.startswith("On a day when you do remote work")]
    hours = s20[cols]
    valid = ~((hours < 0).any(axis=1) | (hours > 24).any(axis=1) | (hours.sum(axis=1) > 24))
    raw = hours.loc[valid, col(s20, "remote work, how many hours would you spend doing the following activities? - Preparing")].mean()
    proc = t[(t.survey_year == 2020) & (t.setting == "Remote day") & (t.activity == "Preparing for work and commuting") & (t.valid_day == 1)]
    check("Remote-day commuting hours 2020", raw, proc.hours.mean())

    most = [c for c in s20.columns if c.startswith("From the following, please select the most significant")]
    raw = sum((s20[c] == "Feeling left out and/or isolated").sum() for c in most)
    proc = bw[(bw.topic == "Remote working barrier") & (bw.item == "Feeling isolated")].most_count.sum()
    check("Feeling isolated picked as most significant 2020", raw, proc)

    report = pd.DataFrame(checks, columns=["Check", "Raw data", "Processed data", "Result"])
    print(report.to_string(index=False))
    if (report.Result == "FAIL").any():
        sys.exit(1)


if __name__ == "__main__":
    main()
