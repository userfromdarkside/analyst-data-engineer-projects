# Data dictionary

## Source

| | |
|---|---|
| Dataset | ABS Retail Trade, Australia (catalogue 8501.0), monthly turnover by state and industry |
| Extract used | `aus_retail` from the tsibbledata R package, mirrored as CSV by Rdatasets |
| Grain | One row per month × state × industry |
| Period in extract | April 1982 to December 2018 |
| Rows | 64,532 |

## Source fields

| Field | Type | Description | Used |
|---|---|---|---|
| `State` | text | State or territory, 8 values | Yes |
| `Industry` | text | ABS industry: 6 groups and 14 subgroups in one column | Groups only |
| `Series ID` | text | ABS series identifier | No |
| `Month` | text | Month as `YYYY Mon` | Yes |
| `Turnover` | number | Retail turnover, $ millions, current prices, original (not seasonally adjusted) | Yes |

## Transformation rules

| # | Rule | Reason |
|---|---|---|
| T1 | Keep rows where `Industry` is one of the 6 groups | Groups and subgroups together would double count |
| T2 | Keep January 2000 onward | Scope agreed in the BRD |
| T3 | Rename the groups to short labels | Readable chart labels |
| T4 | Build a state × group series only if every month is present | No partial series reach the dashboard |
| T5 | All retail for a state = sum of its available groups; flag the state as partial if any group is missing | FR-08 |
| T6 | Australia = sum of the states, by group | The extract has no national rows |

## Output: `dashboard/data.js`

| Field | Description |
|---|---|
| `months` | 228 months, `YYYY-MM`, January 2000 to December 2018 |
| `states` | Australia plus 8 states and territories |
| `industries` | All retail plus the 6 groups |
| `series[state][industry]` | Monthly turnover in $ millions, one value per month. Absent where the ABS does not publish the series |
| `partial` | States whose total excludes unpublished groups, and which groups |

## Output: `outputs/kpi_summary.csv`

One row per state × industry with every KPI in section 6 of the BRD, as at the latest month.

## Data quality rules

| Rule | Enforced by |
|---|---|
| No duplicate month × state × industry rows | Assertion in `build_data.py` |
| No missing or non-positive turnover | Assertion in `build_data.py` |
| Each group equals the sum of its subgroups in the source | `test_groups_equal_their_subgroups_in_raw_file` |
| All retail equals the sum of groups; Australia equals the sum of states | `test_all_retail_is_sum_of_groups`, `test_australia_is_sum_of_states` |
| Unpublished series are flagged, never filled | `test_unpublished_series_are_flagged_not_filled` |
