# E-commerce sales and customer analysis in SQL

A SQL case study on the Olist marketplace: 96,211 delivered orders from 93,104 customers, worth R$15.4M, between January 2017 and August 2018. Nine SQL queries answer five business questions, and the answers point to three actions.

**Tools:** SQL (DuckDB), Python (pandas, matplotlib) for running the queries and drawing charts.
**SQL used:** CTEs, window functions (`LAG`, `NTILE`, rolling averages, cumulative sums), cohort analysis, RFM segmentation, data-quality checks.

## What the analysis found

| Question | Answer |
|---|---|
| Is the business growing? | Revenue for Jan-Aug 2018 was 2.4x the same months of 2017, but growth stopped in 2018: monthly revenue has sat between R$1.0M and R$1.1M since January. |
| Do customers come back? | Rarely. 97.0% of customers ordered once. Repeat buyers are 3.0% of customers and 5.6% of revenue, and only 0.47% of a cohort orders again in the following month. |
| What hurts customer satisfaction? | Late delivery. Orders that arrive on time average 4.29 stars; orders 8+ days late average 1.70. Late orders are 6.7% of orders but 32.7% of all 1-2 star reviews. |
| Where does revenue come from? | It is concentrated. 18 of 74 categories make 80% of item revenue, the top 10% of sellers (295 of 2,945) make 67%, and three states (SP, RJ, MG) make 62.5%. |
| Where is delivery weakest? | Rio de Janeiro is the second-largest market (12.8% of orders) and 12.1% of its orders arrive late, against 4.5% in São Paulo. Northeastern states are worse: 21.5% in Alagoas, 17.5% in Maranhão. |

## Recommendations

1. **Fix late deliveries in Rio de Janeiro first.** It combines high volume with a late rate more than two and a half times São Paulo's, and late orders drive a third of bad reviews. Review carrier performance and delivery promises for RJ before the smaller northeastern states.
2. **Start a win-back campaign for lapsed high-spend customers.** 13,739 customers spent R$307 on average and last ordered 391 days ago on average. They are 14.8% of customers and 27.5% of revenue. With growth flat, repeat purchase is the cheapest revenue available.
3. **Manage the top 295 sellers as key accounts.** Two-thirds of revenue depends on them. Losing a few would be visible in the monthly numbers.

## Charts

![Monthly revenue](charts/monthly_revenue.png)

![Review score by delivery outcome](charts/delivery_vs_reviews.png)

![Category Pareto](charts/category_pareto.png)

![Cohort retention](charts/cohort_retention.png)

![Seller concentration](charts/seller_concentration.png)

## The queries

| File | Business question | SQL technique |
|---|---|---|
| [`00_load.sql`](sql/00_load.sql) | Builds the tables and one order-level fact view | CTEs, joins |
| [`01_data_quality.sql`](sql/01_data_quality.sql) | Can the data be trusted? | Duplicate, orphan and reconciliation checks |
| [`02_monthly_revenue.sql`](sql/02_monthly_revenue.sql) | Is revenue growing? | `LAG`, rolling window average |
| [`03_cohort_retention.sql`](sql/03_cohort_retention.sql) | Do customers return, and when? | Cohort analysis |
| [`04_repeat_purchase.sql`](sql/04_repeat_purchase.sql) | How much revenue is repeat business? | Aggregates over window totals |
| [`05_rfm_segments.sql`](sql/05_rfm_segments.sql) | Which customer groups matter most? | `NTILE`, RFM scoring |
| [`06_delivery_vs_reviews.sql`](sql/06_delivery_vs_reviews.sql) | Does late delivery hurt reviews? | Bucketing with `CASE`, date arithmetic |
| [`07_category_pareto.sql`](sql/07_category_pareto.sql) | Which categories carry the revenue? | Cumulative window sum |
| [`08_state_performance.sql`](sql/08_state_performance.sql) | How do states differ on demand and delivery? | Conditional aggregation |
| [`09_seller_concentration.sql`](sql/09_seller_concentration.sql) | How dependent is revenue on top sellers? | Deciles with `NTILE` |

Every query's output is saved in [`results/`](results).

## Scope and definitions

- **Orders:** delivered orders only, so revenue is money the business kept. Cancelled and unavailable orders are excluded.
- **Period:** January 2017 to August 2018. Earlier and later months hold only a handful of orders.
- **Revenue:** item price plus freight. Category and seller views use item price only.
- **Customer:** `customer_unique_id`. The dataset issues a new `customer_id` for every order, so counting that field would hide every repeat purchase.
- **Late:** delivered after the estimated delivery date shown to the customer.

## Data quality

Checked before analysis in [`01_data_quality.sql`](sql/01_data_quality.sql):

- No duplicate orders, no orders without a customer, no items with a missing product or a price of zero.
- 775 orders have no items. They are cancelled or unavailable orders and fall outside the scope.
- 8 delivered orders have no delivery date. They are excluded from delivery metrics.
- 610 products have no category. They are grouped as `unknown` (1.3% of item revenue).
- 547 orders have more than one review. Scores are averaged to keep one row per order.
- 309 delivered orders were paid an amount that differs from items plus freight by more than R$1. Revenue uses items plus freight throughout, so it is consistent across queries.

## Limits

- The data is a public sample released by Olist, not the full order book, and ends in 2018.
- Late delivery and low reviews move together, but this is correlation. Late orders may also be the complex, multi-seller ones.
- Retention may be understated: a customer who checks out under different details could receive a new unique ID.

## Run it

```bash
pip install -r requirements.txt
bash scripts/download_data.sh   # downloads the CSVs into data/raw/
python run_analysis.py          # runs every query, writes results/ and charts/
```

## Data source

[Olist public e-commerce dataset](https://github.com/olist/work-at-olist-data), published by Olist. The raw files are downloaded by the script and are not stored in this repository.
