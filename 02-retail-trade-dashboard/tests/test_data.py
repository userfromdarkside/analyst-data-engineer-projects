"""Data tests: the pipeline output reconciles to the raw ABS file and the KPI
definitions give the same answer when recalculated independently.
Run with: pytest tests/test_data.py
"""
import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
RAW = pd.read_csv(ROOT / "data" / "raw" / "aus_retail.csv")
RAW["month"] = pd.to_datetime(RAW["Month"], format="%Y %b")
DATA = json.loads((ROOT / "dashboard" / "data.js").read_text().removeprefix("window.RETAIL_DATA = ").rstrip(";\n"))
KPI = pd.read_csv(ROOT / "outputs" / "kpi_summary.csv").set_index(["state", "industry"])


def test_period_is_complete():                                   # UAT-01
    assert DATA["months"][0] == "2000-01" and DATA["months"][-1] == "2018-12"
    assert len(DATA["months"]) == 19 * 12


def test_every_series_has_every_month():                         # UAT-02
    for state, by_industry in DATA["series"].items():
        for industry, values in by_industry.items():
            assert len(values) == len(DATA["months"]), (state, industry)
            assert all(v > 0 for v in values), (state, industry)


def test_group_series_match_raw_file():                          # UAT-03
    raw = RAW[(RAW["State"] == "Victoria") & (RAW["Industry"] == "Food retailing") & (RAW["month"] >= "2000-01-01")]
    assert DATA["series"]["Victoria"]["Food"] == pytest.approx(raw.sort_values("month")["Turnover"].tolist())


def test_groups_equal_their_subgroups_in_raw_file():             # UAT-04: guards against double counting
    latest = RAW[(RAW["State"] == "New South Wales") & (RAW["month"] == "2018-12-01")].set_index("Industry")["Turnover"]
    subgroups = ["Supermarket and grocery stores", "Liquor retailing", "Other specialised food retailing"]
    assert latest[subgroups].sum() == pytest.approx(latest["Food retailing"], abs=0.2)


def test_all_retail_is_sum_of_groups():                          # UAT-05
    vic = DATA["series"]["Victoria"]
    groups = [g for g in DATA["industries"] if g != "All retail"]
    for i in (0, 100, -1):
        assert vic["All retail"][i] == pytest.approx(sum(vic[g][i] for g in groups), abs=0.1)


def test_australia_is_sum_of_states():                           # UAT-06
    states = [s for s in DATA["states"] if s != "Australia"]
    for i in (0, -1):
        assert DATA["series"]["Australia"]["Food"][i] == pytest.approx(
            sum(DATA["series"][s]["Food"][i] for s in states), abs=0.1)


def test_unpublished_series_are_flagged_not_filled():            # UAT-07
    flagged = {p["state"]: p["missing"] for p in DATA["partial"]}
    assert set(flagged) == {"Tasmania", "Northern Territory"}
    for state, missing in flagged.items():
        for industry in missing:
            assert industry not in DATA["series"][state]


def test_kpis_recalculated_from_raw():                           # UAT-08
    raw = RAW[(RAW["State"] == "Queensland") & (RAW["Industry"] == "Household goods retailing")].set_index("month")["Turnover"]
    year = lambda y: raw[str(y)].sum()
    row = KPI.loc[("Queensland", "Household goods")]
    assert row["annual_turnover_m"] == pytest.approx(year(2018), abs=0.1)
    assert row["annual_growth_pct"] == pytest.approx(100 * (year(2018) / year(2017) - 1), abs=0.01)
    assert row["latest_month_yoy_pct"] == pytest.approx(100 * (raw["2018-12-01"] / raw["2017-12-01"] - 1), abs=0.01)
    assert row["cagr_5y_pct"] == pytest.approx(100 * ((year(2018) / year(2013)) ** 0.2 - 1), abs=0.01)


def test_state_shares_sum_to_100():                              # UAT-09
    shares = KPI.xs("All retail", level="industry")["share_of_national_pct"].drop("Australia")
    assert shares.sum() == pytest.approx(100, abs=0.05)
