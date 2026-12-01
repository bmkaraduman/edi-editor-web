#!/bin/sh
# The weekly refresh of giftdetect.com, up to a checked build in dist/:
#
#   scripts/weekly.sh
#
#   1. which shops are active   Awin's feed list: newly approved shops come in, a country opens
#                               with its first shop (scripts/awin_feeds.py prints the picture)
#   2. fresh ingest             every country's feed products are rebuilt from today's feeds, so
#                               what a shop no longer sells is gone; a country whose feeds fail
#                               keeps last week's products (scripts/ci_ingest.py)
#   3. train, prune, export     the texts of products that left are dropped, dist/ is built
#   4. check                    refuses a broken or shrunken build (scripts/check_dist.py)
#
# It does not publish and it writes no product texts: the scheduled Claude task that starts it
# does both afterwards (see README, "Haftalık güncelleme").
set -e
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
export INGEST_LIMITS="${INGEST_LIMITS:-US=40 GB=60 DE=200 NL=250 FR=400 IT=300}"
rm -f "${TMPDIR:-/tmp}/giftdetect-awin-feedlist.csv"      # today's feed list, not a cached one
$PY -c "import os, tempfile; p = os.path.join(tempfile.gettempdir(), 'giftdetect-awin-feedlist.csv'); os.path.exists(p) and os.remove(p)"
$PY scripts/awin_feeds.py
$PY scripts/ci_ingest.py
$PY -m app.ml.train
$PY scripts/product_texts.py prune
$PY scripts/export_static.py dist
$PY scripts/check_dist.py dist
