#!/bin/bash
# Kamal AI - run locally (Linux / Mac)
# Uses a virtual environment so system Python is left untouched.
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt
.venv/bin/python app.py
