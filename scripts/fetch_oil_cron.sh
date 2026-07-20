#!/bin/bash
PROJECT_DIR="/home/mbola/Bureau/python/petrolprediction"
cd "$PROJECT_DIR" || exit 1
/usr/bin/python3 manage.py fetch_oil_prices --code BRENT_CRUDE_USD >> "$PROJECT_DIR/logs/fetch_oil.log" 2>&1
