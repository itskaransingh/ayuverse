#!/usr/bin/env bash
# Download the SARIT TEI texts (CC BY-SA 3.0) and build data/verses.json.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p data/raw
BASE=https://raw.githubusercontent.com/sarit/SARIT-corpus/master
for f in carakasamhita astangahrdayasamhita susrutasamhita; do
  [ -s "data/raw/$f.xml" ] || curl -fsSL "$BASE/$f.xml" -o "data/raw/$f.xml"
done
python3 backend/ayuverse/ingest.py data/raw/carakasamhita.xml data/raw/astangahrdayasamhita.xml data/raw/susrutasamhita.xml data/verses.json
