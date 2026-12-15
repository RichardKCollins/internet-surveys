#!/usr/bin/env bash
# Install internet-surveys on Debian 12/13 (or Ubuntu). Run from the repo folder.
# Uses sudo for apt and for Playwright's system libraries; everything else stays in ./.venv
set -euo pipefail
cd "$(dirname "$0")"
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip ca-certificates
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
# Headless Chromium plus the system libraries it needs (fonts, nss, etc.)
python -m playwright install --with-deps chromium
[ -f config.toml ] || cp config.example.toml config.toml
python -m unittest discover -s tests -q
echo
echo "Installed. Edit config.toml to describe this machine and network, then see README.md."
