#!/bin/bash
PROJECT_DIR="/home/mbola/Bureau/python/petrolprediction"
cd "$PROJECT_DIR" || exit 1
/usr/bin/python3 manage.py predict_next --code BRENT_CRUDE_USD >> "$PROJECT_DIR/logs/predict.log" 2>&1
