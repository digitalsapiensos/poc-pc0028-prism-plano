#!/usr/bin/env bash
# Scan the whole history and the working tree with gitleaks, keep the reports, and push only if clean.
# Usage: scripts/push-seguro.sh <git push args...>
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
sha=$(git -C "$repo" rev-parse --short HEAD)
out="${PC28_ESCANEOS:-$HOME/ejecuciones/pc0028-gitleaks}"
mkdir -p "$out"
stamp=$(date -u +%Y%m%dT%H%M%SZ)
gitleaks git "$repo" --log-opts="--all" --redact --no-banner --report-format json --report-path "$out/$stamp-$sha-git.json"
gitleaks dir "$repo" --redact --no-banner --report-format json --report-path "$out/$stamp-$sha-dir.json"
line="$stamp HEAD=$sha gitleaks=$(gitleaks version) history+tree clean; reports $out/$stamp-$sha-{git,dir}.json"
echo "$line" | tee -a "$out/escaneos.log"
git -C "$repo" push "$@"
