#!/bin/sh
# Sets up a local virtualenv on first run, then launches the tool.
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "First run: setting up environment..."
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
exec .venv/bin/python mp3cover.py "$@"
