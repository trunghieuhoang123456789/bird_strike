#!/usr/bin/env bash
# Run the whole project, start to finish (about 1 minute after the 9 MB download).
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python}"

$PY scripts/download_data.py                  # 0. get the data (no account needed)
$PY scripts/build_dataset.py                  # steps 1, 3, 4: clean, attach bird mass, true airspeed, energy
$PY scripts/analyze.py                        # steps 2, 5, 6, 7: charts, certification, damage curve, sensitivity
$PY scripts/build_app_data.py                 # small files the web app reads
$PY scripts/make_notebooks.py                 # rebuild the walk-through notebooks ...
$PY -m nbconvert --to notebook --execute --inplace notebooks/*.ipynb   # ... and run them
$PY -m pytest -q                              # checks
$PY -m ruff check .
echo "All done. Start the app with:  streamlit run app/streamlit_app.py"
