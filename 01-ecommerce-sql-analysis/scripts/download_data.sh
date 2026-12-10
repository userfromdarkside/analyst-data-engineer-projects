#!/usr/bin/env bash
# Downloads the Olist public e-commerce dataset into data/raw/.
# Source: https://github.com/olist/work-at-olist-data (published by Olist).
set -euo pipefail
BASE="https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets"
mkdir -p data/raw
for f in olist_orders_dataset olist_customers_dataset olist_order_items_dataset \
         olist_order_payments_dataset olist_order_reviews_dataset olist_products_dataset \
         olist_sellers_dataset product_category_name_translation; do
  echo "Downloading $f.csv"
  curl -sSL -o "data/raw/$f.csv" "$BASE/$f.csv"
done
echo "Done."
