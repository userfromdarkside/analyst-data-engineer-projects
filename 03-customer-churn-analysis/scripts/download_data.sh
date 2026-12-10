#!/usr/bin/env bash
# Downloads the IBM Telco Customer Churn sample dataset into data/raw/.
set -euo pipefail
mkdir -p data/raw
curl -sSL -o data/raw/Telco-Customer-Churn.csv \
  "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
echo "Saved data/raw/Telco-Customer-Churn.csv"
