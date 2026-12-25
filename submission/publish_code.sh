#!/usr/bin/env bash
# Code release helper for the public manuscript repository (MIT licence).
# Initial release already published at:
#   https://github.com/yaoxll/inferred-gold-bias-spatial-omics
#   pinned commit: 9a44483240e3acd51d8a2a2140eae1d912a8d8a0
# Usage: bash submission/publish_code.sh
#   Syncs local changes to origin/main and prints the URL + commit hash to
#   paste into Manuscript.md Data availability if the release commit changes.
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
URL="https://github.com/yaoxll/inferred-gold-bias-spatial-omics.git"
cd "$REPO_DIR"
git add -A
git commit -m "Sync manuscript submission package" || true
if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "$URL"
fi
git branch -M main
git push -u origin main
echo "PUBLIC_REPO_URL=https://github.com/yaoxll/inferred-gold-bias-spatial-omics"
echo "RELEASE_COMMIT=$(git rev-parse HEAD)"
echo "If RELEASE_COMMIT changed, update the commit hash in Manuscript.md Data availability."
