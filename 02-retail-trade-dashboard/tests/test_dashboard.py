"""Browser tests: the figures shown on the dashboard match the pipeline's KPI file
for a sample of filter combinations, and the data-gap rules behave as specified.
Run with: pytest tests/test_dashboard.py   (needs `playwright install chromium`)
"""
import os
from pathlib import Path

import pandas as pd
import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
KPI = pd.read_csv(ROOT / "outputs" / "kpi_summary.csv").set_index(["state", "industry"])
URL = (ROOT / "dashboard" / "index.html").as_uri()

CASES = [
    ("Australia", "All retail"),
    ("Victoria", "Food"),
    ("Western Australia", "Household goods"),
    ("Queensland", "Cafes, restaurants and takeaway"),
    ("Tasmania", "All retail"),
]


@pytest.fixture(scope="module")
def page():
    with sync_playwright() as p:
        chrome = os.environ.get("CHROME_PATH")
        browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome else p.chromium.launch()
        pg = browser.new_page(viewport={"width": 1180, "height": 900})
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        pg.goto(URL)
        yield pg
        browser.close()


def choose(page, state, industry):
    page.select_option("#state", state)
    page.select_option("#industry", industry)


@pytest.mark.parametrize("state,industry", CASES)
def test_tiles_match_kpi_file(page, state, industry):            # UAT-10
    choose(page, state, industry)
    expected = KPI.loc[(state, industry)]
    shown = lambda el: float(page.get_attribute(el, "data-value"))
    assert shown("#kpi-turnover") == pytest.approx(expected["annual_turnover_m"], abs=0.1)
    assert shown("#kpi-growth") == pytest.approx(expected["annual_growth_pct"], abs=0.01)
    assert shown("#kpi-month-yoy") == pytest.approx(expected["latest_month_yoy_pct"], abs=0.01)
    assert shown("#kpi-cagr") == pytest.approx(expected["cagr_5y_pct"], abs=0.01)


def test_tile_formatting(page):                                  # UAT-11
    choose(page, "Australia", "All retail")
    assert page.inner_text("#kpi-turnover") == "$319.0B"
    assert page.inner_text("#kpi-growth") == "+3.0%"
    choose(page, "Western Australia", "Household goods")
    assert page.inner_text("#kpi-growth").startswith("−")        # a fall shows a minus sign
    assert "down" in page.get_attribute("#kpi-growth", "class")


def test_partial_total_is_flagged(page):                         # UAT-12
    choose(page, "Tasmania", "All retail")
    assert page.is_visible("#notice")
    assert "Department stores" in page.inner_text("#notice")
    choose(page, "Victoria", "Food")
    assert not page.is_visible("#notice")


def test_unpublished_series_shows_no_figures(page):              # UAT-13
    choose(page, "Northern Territory", "Department stores")
    assert page.inner_text("#kpi-turnover") == "n/a"
    assert "does not publish" in page.inner_text("#notice")


def test_table_view_lists_every_available_group(page):           # UAT-14
    choose(page, "Victoria", "All retail")
    page.click("summary")
    assert page.locator("#table tr").count() == 1 + 7             # header + All retail + six groups


def test_trend_period_filter(page):                              # UAT-15
    choose(page, "Victoria", "All retail")
    points = lambda: page.evaluate("Chart.getChart('trend').data.labels.length")
    page.select_option("#period", "60");  assert points() == 60
    page.select_option("#period", "120"); assert points() == 120
    page.select_option("#period", "0");   assert points() == 228 - 11


def test_no_javascript_errors(page):                             # UAT-16
    assert page.errors == []


def test_fits_a_phone_screen(page):                              # UAT-17
    page.set_viewport_size({"width": 390, "height": 800})
    choose(page, "Australian Capital Territory", "Clothing, footwear and accessories")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.set_viewport_size({"width": 1180, "height": 900})


def test_seasonal_index_matches_recalculation(page):             # UAT-18
    import json
    data = json.loads((ROOT / "dashboard" / "data.js").read_text().removeprefix("window.RETAIL_DATA = ").rstrip(";\n"))
    choose(page, "Australia", "Department stores")
    last5 = pd.Series(data["series"]["Australia"]["Department stores"][-60:],
                      index=pd.to_datetime(data["months"][-60:]))
    expected = (100 * last5.groupby(last5.index.month).mean() / last5.mean()).tolist()
    shown = page.evaluate("Chart.getChart('season').data.datasets[0].data")
    assert shown == pytest.approx(expected, abs=0.01)


def test_state_comparison_matches_kpi_file(page):                # UAT-19
    choose(page, "Australia", "Food")
    shown = page.evaluate("Chart.getChart('states').data.datasets[0].data")
    expected = KPI.xs("Food", level="industry")["annual_turnover_m"].drop("Australia").sort_values(ascending=False)
    assert shown == pytest.approx(expected.tolist(), abs=0.1)


def test_filters_work_from_the_keyboard(page):                   # UAT-20
    choose(page, "Australia", "All retail")
    page.focus("#state")
    page.keyboard.press("ArrowDown")
    assert page.input_value("#state") == "New South Wales"
    assert float(page.get_attribute("#kpi-turnover", "data-value")) == pytest.approx(
        KPI.loc[("New South Wales", "All retail"), "annual_turnover_m"], abs=0.1)


def test_dark_mode_renders(page):                                # UAT-21
    page.emulate_media(color_scheme="dark")
    choose(page, "Victoria", "Food")
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(16, 16, 16)"
    assert page.evaluate("Chart.getChart('trend').data.datasets[0].borderColor") == "#338ced"
    page.emulate_media(color_scheme="light")
