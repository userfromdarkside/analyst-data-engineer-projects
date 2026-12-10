# Retail trade dashboard: a business analysis case study

A business analysis project taken from problem to tested product: requirements, process maps, user stories, a data pipeline, an interactive dashboard, and 25 automated tests that trace back to the requirements.

The client is hypothetical: a shopping-centre owner whose leasing team rebuilds a retail report by hand each month. The data is real: ABS Retail Trade turnover by state and industry group, January 2000 to December 2018.

![Dashboard](docs/dashboard.png)

**Skills shown:** requirements gathering and documentation, process mapping (as-is and to-be), user stories with acceptance criteria, KPI definition, data dictionary, UAT and traceability, Python (pandas), JavaScript (Chart.js), automated testing (pytest, Playwright).

## Business analysis documents

| Document | What it contains |
|---|---|
| [Business requirements](requirements/01-business-requirements.md) | Problem, objectives and success measures, stakeholders, scope, KPI definitions, 10 functional and 5 non-functional requirements, data gaps, risks |
| [Process maps](requirements/02-process-maps.md) | As-is and to-be flows of the monthly reporting process, with pain points mapped to requirements |
| [User stories](requirements/03-user-stories.md) | 10 stories with acceptance criteria and MoSCoW priorities |
| [Data dictionary](requirements/04-data-dictionary.md) | Source fields, transformation rules, outputs, data quality rules |
| [Test plan and traceability](requirements/05-uat-and-traceability.md) | 21 test cases (25 automated tests) with results, and a matrix linking objective → requirement → story → test |

## What the dashboard shows

Figures are for the 12 months to December 2018.

- **National retail turnover was $319.0B, up 3.0%** on the year before, and has grown 3.8% a year over 5 years.
- **Victoria was the fastest-growing large state at 5.2%.** Western Australia was the only state to shrink (−0.1%), pulled down by household goods (−6.9%).
- **Food is 40.9% of all retail turnover** and grew 3.8%.
- **Department stores are flat:** 0.3% growth on the year and 0.6% a year over 5 years, against 3.8% for retail as a whole.
- **December is 30% above an average month** for retail overall and 83% above for department stores. February is the weakest month.

For a leasing team, this points to food and cafes as the dependable categories, caution on department store space, and a different conversation in Western Australia than in Victoria.

## Decisions worth noting

- **Groups, not subgroups.** The source file mixes 6 industry groups with their 14 subgroups. Summing everything double counts turnover. The pipeline keeps the groups, and a test proves each group equals its subgroups.
- **Gaps are shown, never filled.** The ABS does not publish Department stores or Other retailing for Tasmania and the Northern Territory. The dashboard shows a warning on those totals and no figure for the missing series.
- **Annual growth, not monthly.** Retail is strongly seasonal, so month-on-month change mostly shows the calendar. Every growth KPI compares 12 months with 12 months.
- **One definition per KPI.** The pipeline and the dashboard both implement the definitions in the requirements, and browser tests confirm the figures on screen match the pipeline.

## Run it

```bash
pip install -r requirements.txt
bash scripts/download_data.sh     # downloads the ABS extract to data/raw/
python src/build_data.py          # writes dashboard/data.js and outputs/kpi_summary.csv
open dashboard/index.html         # no server needed

playwright install chromium       # once, for the browser tests
pytest tests                      # 25 passed
```

## Structure

```
requirements/   business analysis documents
src/            build_data.py: cleaning, validation, KPI calculation
dashboard/      index.html, data.js, Chart.js (vendored)
tests/          data tests and browser tests
outputs/        kpi_summary.csv: every KPI for every state and industry group
```

## Data source and limits

- Australian Bureau of Statistics, Retail Trade, Australia (catalogue 8501.0), via the `aus_retail` dataset in the tsibbledata R package, [mirrored as CSV by Rdatasets](https://github.com/vincentarelbundock/Rdatasets). ABS data is licensed CC BY 4.0.
- The public extract ends in December 2018, so the figures are not current.
- Turnover is in current prices and is not seasonally adjusted.
- The Australian total excludes Department stores and Other retailing in Tasmania and the Northern Territory.
