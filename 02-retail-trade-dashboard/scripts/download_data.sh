#!/usr/bin/env bash
# Downloads ABS Retail Trade turnover by state and industry (catalogue 8501.0),
# as packaged in the tsibbledata `aus_retail` dataset and mirrored as CSV by Rdatasets.
set -euo pipefail
mkdir -p data/raw
curl -sSL -o data/raw/aus_retail.csv \
  "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/tsibbledata/aus_retail.csv"
echo "Saved data/raw/aus_retail.csv"
