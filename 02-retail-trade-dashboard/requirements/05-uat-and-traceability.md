# Test plan, results and traceability

All 25 tests are automated and passed on 10 December 2026. Data tests run against the pipeline output; browser tests drive the dashboard in Chrome through Playwright.

```bash
pytest tests        # 25 passed
```

## Test cases

| ID | What is checked | Test | Result |
|---|---|---|---|
| UAT-01 | The period is January 2000 to December 2018 with no missing months | `test_period_is_complete` | Pass |
| UAT-02 | Every series has a value for every month | `test_every_series_has_every_month` | Pass |
| UAT-03 | A sample series matches the source file exactly | `test_group_series_match_raw_file` | Pass |
| UAT-04 | A group equals the sum of its subgroups in the source, so using groups only avoids double counting | `test_groups_equal_their_subgroups_in_raw_file` | Pass |
| UAT-05 | All retail equals the sum of the 6 groups | `test_all_retail_is_sum_of_groups` | Pass |
| UAT-06 | Australia equals the sum of the states | `test_australia_is_sum_of_states` | Pass |
| UAT-07 | Unpublished series are flagged and not filled | `test_unpublished_series_are_flagged_not_filled` | Pass |
| UAT-08 | The four KPIs match an independent recalculation from the source file | `test_kpis_recalculated_from_raw` | Pass |
| UAT-09 | State shares of national turnover sum to 100% | `test_state_shares_sum_to_100` | Pass |
| UAT-10 | The four figures on screen match the KPI file for 5 state and industry combinations | `test_tiles_match_kpi_file` (5 cases) | Pass |
| UAT-11 | Figures are formatted as specified; a fall shows a minus sign | `test_tile_formatting` | Pass |
| UAT-12 | A partial total shows a warning; a complete series does not | `test_partial_total_is_flagged` | Pass |
| UAT-13 | An unpublished series shows no figures and a message | `test_unpublished_series_shows_no_figures` | Pass |
| UAT-14 | The table view lists every available industry group | `test_table_view_lists_every_available_group` | Pass |
| UAT-15 | The trend period filter shows exactly 5 years, 10 years, or all months | `test_trend_period_filter` | Pass |
| UAT-16 | The page raises no JavaScript errors during the run | `test_no_javascript_errors` | Pass |
| UAT-17 | The page fits a 390 px phone screen without sideways scrolling | `test_fits_a_phone_screen` | Pass |
| UAT-18 | The seasonal index on screen matches an independent recalculation | `test_seasonal_index_matches_recalculation` | Pass |
| UAT-19 | The state comparison matches the KPI file, largest state first | `test_state_comparison_matches_kpi_file` | Pass |
| UAT-20 | Filters can be changed from the keyboard and the figures update | `test_filters_work_from_the_keyboard` | Pass |
| UAT-21 | Dark mode applies the dark surface and series colours | `test_dark_mode_renders` | Pass |

UAT-17 failed on its first run: chart cards overflowed the phone screen. The layout was fixed and long chart labels now wrap. The test passes.

## Traceability matrix

| Objective | Requirement | User story | Tests |
|---|---|---|---|
| OBJ-1 Self-service | FR-01, FR-02 Filters | US-01 | UAT-10 |
| OBJ-1 Self-service | FR-03 Headline KPIs | US-02 | UAT-08, UAT-10, UAT-11 |
| OBJ-1 Self-service | FR-04 Trend | US-03 | UAT-15 |
| OBJ-1 Self-service | FR-05 Compare industry groups | US-04 | UAT-14 |
| OBJ-1 Self-service | FR-06 Compare states | US-05 | UAT-09, UAT-19 |
| OBJ-1 Self-service | FR-07 Seasonal pattern | US-06 | UAT-18 |
| OBJ-4 Trust | FR-08 Gaps flagged | US-07 | UAT-07, UAT-12, UAT-13 |
| OBJ-1 Self-service | FR-09 Table view | US-08 | UAT-14 |
| OBJ-2 Faster update | FR-10 Scripted refresh | US-09 | UAT-01, UAT-02 |
| OBJ-3 One definition | KPI definitions | US-02 | UAT-08, UAT-10 |
| OBJ-4 Trust | NFR-03 Reconciles to source | US-02 | UAT-03 to UAT-06, UAT-08 |
| OBJ-1 Self-service | NFR-02 Phone screen | US-10 | UAT-17 |
| OBJ-1 Self-service | NFR-04 Accessible, NFR-05 Dark mode | US-01 | UAT-11, UAT-14, UAT-20, UAT-21 |

## Not covered by automated tests

- OBJ-1 and OBJ-2 timings (30 seconds, 5 minutes) need real users and are not measured here.
- Hover text on the charts is not tested.
- The tests run in Chrome only.
