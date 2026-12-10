# Business requirements: retail trade dashboard

| | |
|---|---|
| Document | Business requirements document (BRD) |
| Version | 1.0 |
| Status | Baselined for build |
| Client | Hypothetical. The scenario is written for this case study; the data is real ABS data. |

## 1. Background

A shopping-centre owner with centres in several states has a Leasing Strategy team that decides which retail categories to prioritise when leases come up. The team tracks ABS Retail Trade figures to see which categories and states are growing.

Today one reporting analyst rebuilds an Excel pack by hand each month. The as-is process and its pain points are mapped in [02-process-maps.md](02-process-maps.md).

## 2. Problem statement

Leasing managers cannot answer a simple question ("how is clothing doing in Victoria compared with last year?") without asking the analyst and waiting. The monthly pack takes about a day to produce, uses formulas that differ between tabs, and has no checks that totals match the source.

## 3. Objectives and success measures

| ID | Objective | Success measure |
|---|---|---|
| OBJ-1 | Leasing managers answer category and state questions themselves | A manager can get annual turnover and growth for any state and industry group in under 30 seconds, without the analyst |
| OBJ-2 | Cut the effort of the monthly update | The update is one command and takes under 5 minutes |
| OBJ-3 | One definition for every figure | Each KPI is defined once (section 6) and automated tests confirm the dashboard matches it |
| OBJ-4 | Figures can be trusted | Every figure reconciles to the ABS source within $0.1M, and data gaps are shown, never estimated |

## 4. Stakeholders

| Stakeholder | Role in this project | Needs |
|---|---|---|
| Head of Leasing Strategy | Sponsor, approves requirements | A reliable view for quarterly planning |
| Leasing managers (state-based) | Primary users | Quick answers for their state and categories, on a phone between meetings |
| Reporting analyst | Current process owner, future maintainer | Less manual work, a clear way to check the numbers |
| Finance business partner | Consulted | Definitions consistent with how growth is reported elsewhere |
| IT | Informed | No new servers or licences |

## 5. Scope

**In scope**

- Monthly retail turnover for the 8 states and territories and Australia
- The 6 ABS industry groups and their total
- January 2000 onward
- Headline KPIs, trend, comparison across groups and states, seasonal pattern

**Out of scope for release 1**

- The 14 industry subgroups (for example supermarkets within food)
- Seasonally adjusted and trend series
- Forecasts
- Tenant sales data from the centres themselves

## 6. KPI definitions

These definitions are the single source of truth. The pipeline (`src/build_data.py`) and the dashboard both implement them, and the tests check they agree.

| KPI | Definition | Unit |
|---|---|---|
| Annual turnover | Sum of turnover for the latest 12 months | $ |
| Annual growth | Annual turnover ÷ annual turnover for the 12 months before, minus 1 | % |
| Latest month vs a year earlier | Latest month's turnover ÷ the same month one year earlier, minus 1 | % |
| 5-year growth rate | (Annual turnover ÷ annual turnover 5 years earlier) ^ (1/5), minus 1 | % per year |
| Share of national turnover | A state's annual turnover ÷ Australia's annual turnover, same industry group | % |
| Seasonal index | Average turnover for a calendar month over the last 5 years ÷ average of all months in the same 5 years, × 100 | Index, average month = 100 |

Turnover is in current prices and is not seasonally adjusted. Annual figures are used for growth because one month against the month before mostly shows seasonality.

## 7. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The user can select Australia or any one state or territory | Must |
| FR-02 | The user can select all retail or any one of the 6 industry groups | Must |
| FR-03 | The dashboard shows annual turnover, annual growth, latest month vs a year earlier, and 5-year growth rate for the selection | Must |
| FR-04 | The dashboard shows the trend in rolling 12-month turnover, for the last 5 years, the last 10 years, or since 2000 | Must |
| FR-05 | The dashboard compares annual growth across industry groups for the selected state | Must |
| FR-06 | The dashboard compares annual turnover across states for the selected industry group | Should |
| FR-07 | The dashboard shows the seasonal pattern by calendar month for the selection | Should |
| FR-08 | Where the ABS does not publish a series, the dashboard says so and shows no figure. Totals that exclude an unpublished series are labelled as partial | Must |
| FR-09 | The figures behind the charts are available as a table | Should |
| FR-10 | The data is refreshed by running one download script and one build script | Must |

## 8. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 | Runs as static files in a browser, with no server, database or licence |
| NFR-02 | Usable on a phone screen 390 px wide without sideways scrolling |
| NFR-03 | Every figure reconciles to the source file within $0.1M or 0.01 percentage points |
| NFR-04 | Meaning is never carried by colour alone; filters work with a keyboard; a table view is available |
| NFR-05 | Works in light and dark mode |

## 9. Data requirements and known gaps

- **Source:** ABS Retail Trade, Australia (catalogue 8501.0), monthly turnover by state and industry. Field-level detail is in [04-data-dictionary.md](04-data-dictionary.md).
- **Gap 1:** the ABS does not publish Department stores or Other retailing for Tasmania and the Northern Territory. FR-08 covers this.
- **Gap 2:** the source file holds industry groups and their subgroups in the same column. Adding all rows would double count turnover. The pipeline keeps the 6 groups only, and a test confirms a group equals the sum of its subgroups.
- **Gap 3:** the public extract used for this case study ends in December 2018. The pipeline does not depend on the end date.

## 10. Assumptions, constraints and risks

| Type | Item | Response |
|---|---|---|
| Assumption | Managers compare categories at group level; subgroups can wait for release 2 | Confirm with the sponsor before build |
| Constraint | No budget for BI licences | Static web page, open-source charting |
| Risk | The ABS changes the layout of its file | The build script fails loudly on missing or duplicate rows instead of publishing wrong numbers |
| Risk | Users read a partial total as a full one | Warning shown whenever a partial total is on screen (FR-08) |
