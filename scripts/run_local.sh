#!/usr/bin/env bash
# Start the Flask backend for local development.
# Usage: bash scripts/run_local.sh
# (Run from the project root; activate your venv first)

set -euo pipefail

BACKEND_DIR="$(dirname "$0")/../backend"

cd "$BACKEND_DIR" || { echo "Cannot find backend/"; exit 1; }

echo "Starting NSCET chatbot backend on http://127.0.0.1:5000 ..."
python -m app.main
