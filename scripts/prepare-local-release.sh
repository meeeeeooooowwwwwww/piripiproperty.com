#!/usr/bin/env bash
# Prepare an exact committed tree for independent direct release. Never deploys.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
sha="$(git rev-parse HEAD)"
state="$HOME/.local/state/piripi-release"
mkdir -p "$state"
short="$(printf '%s' "$sha" | cut -c1-12)"
stage="$(mktemp -d "$state/prepare.$short.XXXXXX")"
venv="$HOME/.local/share/piripi-release-deps/venv/bin/python"
test -x "$venv"
git archive --format=tar "$sha" | tar -xf - -C "$stage"
cd "$stage"
export PATH="$(dirname "$venv"):$HOME/.local/opt/node-v24.22.3-linux-x64/bin:$PATH"
export GITHUB_SHA="$sha"
"$venv" scripts/build_content_pages.py
"$venv" scripts/build_social_image.py
bash scripts/check-release-static.sh
printf 'PREPARED_LOCAL_RELEASE commit=%s directory=%s\n' "$sha" "$stage"
printf 'NEXT: run independent browser QA against this exact directory; no deployment has happened.\n'
