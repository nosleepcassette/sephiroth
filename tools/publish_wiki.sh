#!/bin/bash
# publish_wiki.sh — build the Mysticism Wiki and push it to the GitHub Pages repo.
#
# Implements Option A from docs/cassette-help-plan.md (separate Pages repo, own subdomain).
# Deploys to: github.com:nosleepcassette/sephiroth-wiki (served at wiki.cassette.help).
#
# Safety properties:
#   - refuses to publish a tree whose --check is not clean
#   - refuses to publish output containing private material (azimuth/, atlas paths)
#   - never touches cassette-today or the daily-card automation
#   - CNAME and README.md in the Pages repo are preserved across rsync
#
# Usage: tools/publish_wiki.sh   (run after kit says go; kit asked for the footer
#        change 2026-12-29; source commit of the 2026-12-28 session is a separate ask)

set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
SITE_DIR="$HOME/.local/share/sephiroth/wiki/wiki"
PAGES_REMOTE="git@github.com:nosleepcassette/sephiroth-wiki.git"
CNAME_VALUE="wiki.cassette.help"

cd "$REPO"

echo "== check =="
.venv/bin/sefirot wiki --check

echo "== build =="
.venv/bin/sefirot wiki --build

echo "== privacy gate =="
hits=$( { grep -ril -e 'azimuth' -e '.config/azimuth' -e 'atlas/readings' "$SITE_DIR" || true; } | wc -l | tr -d ' ')
if [ "$hits" != "0" ]; then
  echo "ABORT: $hits file(s) in the build mention private material:" >&2
  grep -ril -e 'azimuth' -e '.config/azimuth' -e 'atlas/readings' "$SITE_DIR" >&2 || true
  exit 1
fi

articles=$(grep -o 'with [0-9]* articles' "$SITE_DIR/index.html" | head -1)
echo "built: $articles"

echo "== stage pages repo =="
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
git clone --depth 1 "$PAGES_REMOTE" "$stage/repo"
rsync -a --delete \
  --exclude='.git' \
  --exclude='CNAME' \
  --exclude='README.md' \
  "$SITE_DIR"/ "$stage/repo/"
if [ ! -f "$stage/repo/CNAME" ]; then
  echo "$CNAME_VALUE" > "$stage/repo/CNAME"
fi

cd "$stage/repo"
if git diff --quiet && git diff --cached --quiet && [ -z "$(git ls-files --others --exclude-standard)" ]; then
  echo "nothing changed; live site is already current"
  exit 0
fi

git add -A
git commit -m "publish: rebuild ${articles} ($(date +%Y-%m-%d))"
git push origin main

echo "== verify public artifact (Pages may lag ~1 min; footer must match, not just the count) =="
footer_grep='from kit, with love'
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
  sleep 10
  # cache-buster forces Cloudflare back to origin; plain URL shows what users get
  live_footer=$(curl -s --max-time 15 "https://wiki.cassette.help/?v=$RANDOM$RANDOM" | grep -o '<footer>.*</footer>' | head -1)
  live_count=$(curl -s --max-time 15 "https://wiki.cassette.help/" | grep -o 'with [0-9]* articles' | head -1)
  echo "attempt $i: count='${live_count:-none}' footer='${live_footer:0:60}'"
  if [ "$live_count" = "$articles" ] && echo "$live_footer" | grep -q "$footer_grep" && [ "$live_footer" = "$(grep -o '<footer>.*</footer>' "$SITE_DIR/index.html" | head -1)" ]; then
    echo "VERIFIED LIVE: $articles with the current footer"
    exit 0
  fi
done
echo "WARNING: pushed, but live verification did not confirm the new count within 1 minute." >&2
echo "Check https://wiki.cassette.help/ manually before reporting publication." >&2
exit 2
