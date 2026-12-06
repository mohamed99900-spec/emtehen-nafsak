#!/bin/bash
# Deploy the merged app + the ten subject pages.
set -e
TOKEN_FILE="$1"
export CLOUDFLARE_API_TOKEN="$(cat "$TOKEN_FILE")"
WR=/downloads/deploy-tools/node_modules/.bin/wrangler
cd /tmp/dep/emtehen && $WR deploy 2>&1 | tail -2
for s in english math psych ar phys chem pr ac bm hist; do
  cd /tmp/dep/$s && out=$($WR deploy 2>&1 | tail -2) && echo "$s: OK" || { echo "$s: FAILED"; echo "$out"; }
done
echo ----
echo "ALL DEPLOYED"
