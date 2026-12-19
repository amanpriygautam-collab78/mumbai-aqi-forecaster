#!/bin/bash
# Runs one update every hour until you press Ctrl+C.
cd ~/projects/mumbai-aqi-forecaster
source .venv/bin/activate
while true; do
    echo "===== update at $(date) ====="
    python src/update.py
    sleep 3600
done
