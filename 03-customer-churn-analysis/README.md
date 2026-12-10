# Customer churn analysis

Why do telecom customers leave, and which ones should a retention team call first? An analysis of 7,043 customers in the IBM Telco sample dataset, using segment analysis, significance tests and logistic regression in Python.

**Tools:** Python (pandas, scikit-learn, SciPy, matplotlib).
**Methods:** data cleaning, churn rates by segment, chi-square tests with Cramér's V, logistic regression with 5-fold cross-validation, odds ratios, gains analysis.

## Findings

**26.5% of customers churned, and they were the higher-paying ones.** Churned customers paid $74 a month on average against $61 for those who stayed, so they account for 30.5% of monthly revenue ($139,131 of $456,117).

**Contract type and tenure matter most.**

| Segment | Churn rate |
|---|---|
| Month-to-month contract | 42.7% |
| One-year contract | 11.3% |
| Two-year contract | 2.8% |
| First 12 months as a customer | 47.4% |
| Customer for 49-72 months | 9.5% |

Month-to-month customers in their first year are 28.3% of the base and 54.8% of all churners. Their churn rate is 51.4%.

**Three other groups churn at more than twice the rate of their peers:** fibre-optic internet customers (41.9% against 19.0% on DSL), customers paying by electronic check (45.3% against 15-19% for other methods), and internet customers without tech support (41.6% against 15.2% with it).

**Gender makes no difference** (26.9% against 26.2%, p = 0.49).

![Churn rate by segment](charts/churn_by_segment.png)

## What drives churn once other factors are held constant

A logistic regression separates the effects that overlap in the table above. It scores 0.843 ROC AUC under 5-fold cross-validation.

- A two-year contract cuts the odds of churning by 73% against month-to-month (odds ratio 0.27). A one-year contract cuts them by 48% (0.52).
- Fibre-optic customers have 2.7 times the odds of churning of DSL customers, even after allowing for price, contract and tenure.
- Tech support and online security each lower the odds by about 30% (0.73 and 0.71).
- Paying by electronic check raises the odds by 37% against automatic bank transfer (1.37).

![Odds ratios](charts/odds_ratios.png)

## Who to call first

Every customer was scored by a model that had not seen them (out-of-fold predictions), then ranked by risk.

| Customers contacted, highest risk first | Churners reached | Monthly revenue at risk reached |
|---|---|---|
| Top 10% | 28.3% | 32.1% |
| Top 20% | 50.8% | 56.0% |
| Top 30% | 66.0% | 70.4% |

Calling the top 20% reaches half of all churners. Calling customers at random would reach 20%.

![Gains curve](charts/gains_curve.png)

## Recommendations

1. **Offer first-year, month-to-month customers a 12-month contract.** This one group holds more than half of all churn.
2. **Investigate the fibre product.** Its customers have 2.7 times the odds of leaving after allowing for price and contract, which points to service quality or competitor offers. This needs complaint and outage data that the dataset does not have.
3. **Include tech support and online security in the first year.** Both are linked with about 30% lower odds of churning.
4. **Move electronic-check payers to automatic payment.**
5. **Give the retention team the ranked list** and start with the top 20%.

## Limits

- The dataset is an IBM sample for a fictional company. The method carries over to real data; the numbers do not.
- It is a snapshot with no dates, so it shows who has left, not when. Time-to-churn analysis is not possible.
- The findings are associations. Customers who choose a two-year contract may be more loyal to begin with, so moving a customer onto one will not cut their risk by the full 73%. A controlled trial of the contract offer would measure the real effect.
- Monthly charges and services are correlated (fibre costs more), so individual odds ratios for price and service should be read together.

## Run it

```bash
pip install -r requirements.txt
bash scripts/download_data.sh
python churn_analysis.py        # prints the tables, writes outputs/ and charts/
```

## Files

| File | Contents |
|---|---|
| [`churn_analysis.py`](churn_analysis.py) | The full analysis |
| [`outputs/churn_by_segment.csv`](outputs/churn_by_segment.csv) | Churn rate, customers and lost revenue for every segment, with test results |
| [`outputs/odds_ratios.csv`](outputs/odds_ratios.csv) | Every model coefficient as an odds ratio |
| [`outputs/gains_by_risk_decile.csv`](outputs/gains_by_risk_decile.csv) | Churn captured by each risk decile |

## Data source

[IBM Telco Customer Churn sample dataset](https://github.com/IBM/telco-customer-churn-on-icp4d). The file is downloaded by the script and is not stored in this repository.
