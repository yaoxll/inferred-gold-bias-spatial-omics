#!/usr/bin/env bash
# Publish the manuscript repository to a public GitHub repo (MIT licence).
# Usage: GITHUB_USER=<your-login> bash submission/publish_code.sh
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
: "${GITHUB_USER:?Set GITHUB_USER to your GitHub login}"
REPO_NAME="inferred-gold-bias-st"
URL="https://github.com/${GITHUB_USER}/${REPO_NAME}.git"
cd "$REPO_DIR"
git add -A
git commit -m "Final 8-point submission package: limitations, ~5k main text, S1-S5, cover letter" || true
if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "$URL"
fi
git branch -M main
git push -u origin main
echo "PUBLIC_REPO_URL=${URL}"
echo "RELEASE_COMMIT=$(git rev-parse HEAD)"
echo "Next: replace PENDING_REPO_URL and PENDING_RELEASE_COMMIT in Manuscript.md Data availability."
