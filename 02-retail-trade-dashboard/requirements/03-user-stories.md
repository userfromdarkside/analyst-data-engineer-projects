# User stories and acceptance criteria

Priorities use MoSCoW. Each story traces to a requirement in the [BRD](01-business-requirements.md) and to tests in the [UAT plan](05-uat-and-traceability.md).

## US-01 Filter by state and industry (Must) — FR-01, FR-02

As a leasing manager, I want to choose my state and an industry group, so that I only see the figures that matter for my centres.

- Given the dashboard is open, when I choose a state and an industry group, then every figure and chart updates to that selection.
- Given I have made no selection, then the dashboard shows Australia and all retail.

## US-02 See the headline figures (Must) — FR-03

As a leasing manager, I want to see annual turnover and growth for my selection at a glance, so that I can quote them in a tenant meeting.

- Given a selection, then I see annual turnover, annual growth, the latest month against a year earlier, and the 5-year growth rate.
- Given growth is negative, then it is shown with a minus sign and not by colour alone.
- Given any selection, then the figures equal the KPI definitions in the BRD within rounding.

## US-03 See the trend (Must) — FR-04

As the head of leasing strategy, I want to see how turnover has moved over several years, so that I can tell a long-term shift from a short-term dip.

- Given a selection, then I see rolling 12-month turnover over time.
- Given I choose 5 years, 10 years or since 2000, then the chart covers exactly that period.

## US-04 Compare industry groups in my state (Must) — FR-05

As a leasing manager, I want to compare growth across industry groups in my state, so that I know which categories to prioritise when a lease comes up.

- Given a state, then I see annual growth for every industry group the ABS publishes for that state.
- Given an industry group is selected, then it is highlighted in the comparison.

## US-05 Compare states (Should) — FR-06

As the head of leasing strategy, I want to compare turnover across states for a category, so that I can see where a category is largest.

- Given an industry group, then I see annual turnover for each state, largest first.
- Given I hover over a state, then I see its share of national turnover.

## US-06 Understand seasonality (Should) — FR-07

As a leasing manager, I want to see which months are strongest for a category, so that I can time short-term leases and promotions.

- Given a selection, then I see an index for each calendar month where an average month is 100.

## US-07 Trust the gaps (Must) — FR-08

As a leasing manager in Tasmania or the Northern Territory, I want to be told when a figure is missing or partial, so that I do not quote a total that leaves categories out.

- Given the ABS does not publish the selected series, then no figures are shown and a message says so.
- Given a total excludes unpublished series, then a warning names what is excluded.
- Given a complete series, then no warning is shown.

## US-08 Read the figures as a table (Should) — FR-09

As a reporting analyst, I want the figures in a table, so that I can copy them into a paper or check them against the source.

- Given a state, then the table lists every available industry group with its turnover, growth figures and share of the state.

## US-09 Refresh in minutes (Must) — FR-10

As the reporting analyst, I want to refresh the dashboard with one download and one build command, so that the monthly update takes minutes and not a day.

- Given a new ABS file, when I run the two scripts, then the dashboard shows the new month.
- Given the file has missing or duplicate rows, then the build stops with an error and publishes nothing.

## US-10 Use it on my phone (Should) — NFR-02

As a leasing manager, I want the dashboard to fit my phone, so that I can check a figure between meetings.

- Given a screen 390 px wide, then the page does not scroll sideways and long labels wrap.
