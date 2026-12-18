#!/bin/sh
# Installs the `mpthreedit` command into ~/.local/bin.
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -e .
mkdir -p "$HOME/.local/bin"
ln -sf "$(pwd)/.venv/bin/mpthreedit" "$HOME/.local/bin/mpthreedit"
echo "Installed: $HOME/.local/bin/mpthreedit"
case ":$PATH:" in
  *":$HOME/.local/bin:"*) echo "Run it with: mpthreedit" ;;
  *) echo "Add ~/.local/bin to your PATH, then run: mpthreedit" ;;
esac
