"""Cleans the ABS retail trade extract and builds the two files the dashboard needs.

Outputs
    dashboard/data.js          monthly turnover by state and industry group, read by index.html
    outputs/kpi_summary.csv    every KPI for every state x industry, used for checks and the README

Usage
    bash scripts/download_data.sh
    python src/build_data.py
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "aus_retail.csv"

START = "2000-01-01"          # dashboard period (requirement FR-02)
ALL_RETAIL = "All retail"
AUSTRALIA = "Australia"

# The six ABS industry groups. The raw file also holds their 14 subgroups;
# adding groups and subgroups together would double count turnover.
GROUPS = {
    "Food retailing": "Food",
    "Household goods retailing": "Household goods",
    "Clothing, footwear and personal accessory retailing": "Clothing, footwear and accessories",
    "Department stores": "Department stores",
    "Other retailing": "Other retailing",
    "Cafes, restaurants and takeaway food services": "Cafes, restaurants and takeaway",
}
STATE_ORDER = [
    "New South Wales", "Victoria", "Queensland", "Western Australia",
    "South Australia", "Australian Capital Territory", "Tasmania", "Northern Territory",
]


def load_clean() -> pd.DataFrame:
    """One row per month x state x industry group, turnover in $ millions."""
    raw = pd.read_csv(RAW)
    df = raw[raw["Industry"].isin(GROUPS)].copy()
    df["month"] = pd.to_datetime(df["Month"], format="%Y %b")
    df["industry"] = df["Industry"].map(GROUPS)
    df = df.rename(columns={"State": "state", "Turnover": "turnover"})
    df = df[df["month"] >= START][["month", "state", "industry", "turnover"]]

    assert not df.duplicated(["month", "state", "industry"]).any(), "duplicate rows"
    assert df["turnover"].notna().all() and (df["turnover"] > 0).all(), "missing or non-positive turnover"
    return df


def build_series(df: pd.DataFrame) -> tuple[list[str], dict]:
    """Nested dict series[state][industry] -> list of monthly values, plus totals.

    A series is only built where every month is present. "All retail" for a state
    needs all six groups; where the ABS withholds a group (Tasmania and the Northern
    Territory: Department stores, Other retailing) the total is marked partial.
    """
    months = sorted(df["month"].unique())
    wide = df.pivot_table(index="month", columns=["state", "industry"], values="turnover").reindex(months)
    industries = list(GROUPS.values())
    series, partial = {}, []

    for state in STATE_ORDER:
        series[state] = {}
        for ind in industries:
            col = (state, ind)
            if col in wide.columns and wide[col].notna().all():
                series[state][ind] = wide[col].round(1).tolist()
        available = list(series[state])
        series[state][ALL_RETAIL] = wide[state][available].sum(axis=1).round(1).tolist()
        if len(available) < len(industries):
            partial.append({"state": state, "missing": [i for i in industries if i not in available]})

    series[AUSTRALIA] = {}
    for ind in industries + [ALL_RETAIL]:
        cols = [series[s][ind] for s in STATE_ORDER if ind in series[s]]
        series[AUSTRALIA][ind] = [round(sum(v), 1) for v in zip(*cols)]

    return [pd.Timestamp(m).strftime("%Y-%m") for m in months], {"series": series, "partial": partial}


def kpis(values: list[float]) -> dict:
    """The KPI definitions from requirements/01-business-requirements.md, section 6."""
    s = pd.Series(values)
    mat, mat_prev, mat_5y = s.iloc[-12:].sum(), s.iloc[-24:-12].sum(), s.iloc[-72:-60].sum()
    return {
        "annual_turnover_m": round(mat, 1),
        "annual_growth_pct": round(100 * (mat / mat_prev - 1), 2),
        "latest_month_yoy_pct": round(100 * (s.iloc[-1] / s.iloc[-13] - 1), 2),
        "cagr_5y_pct": round(100 * ((mat / mat_5y) ** (1 / 5) - 1), 2),
    }


def main():
    df = load_clean()
    months, built = build_series(df)
    series = built["series"]

    payload = {
        "months": months,
        "states": [AUSTRALIA] + STATE_ORDER,
        "industries": [ALL_RETAIL] + list(GROUPS.values()),
        "series": series,
        "partial": built["partial"],
        "source": "Australian Bureau of Statistics, Retail Trade, Australia (cat. 8501.0), original series, $ millions",
    }
    out = ROOT / "dashboard" / "data.js"
    out.write_text("window.RETAIL_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n")

    rows = []
    for state, by_ind in series.items():
        national = series[AUSTRALIA]
        for ind, values in by_ind.items():
            row = {"state": state, "industry": ind, **kpis(values)}
            row["share_of_national_pct"] = round(100 * sum(values[-12:]) / sum(national[ind][-12:]), 2)
            row["share_of_state_pct"] = round(100 * sum(values[-12:]) / sum(by_ind[ALL_RETAIL][-12:]), 2)
            rows.append(row)
    summary = pd.DataFrame(rows)
    (ROOT / "outputs").mkdir(exist_ok=True)
    summary.to_csv(ROOT / "outputs" / "kpi_summary.csv", index=False)

    print(f"{len(months)} months, {months[0]} to {months[-1]}; wrote {out.stat().st_size / 1024:.0f} KB to {out.name}")
    print("partial totals:", built["partial"])
    print(summary[summary["state"] == AUSTRALIA].to_string(index=False))
    print(summary[summary["industry"] == ALL_RETAIL].to_string(index=False))


if __name__ == "__main__":
    main()
