#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$HOME/smarttour
previous=$(readlink -f "$root/current" || true)
launch() {
  (cd "$1" && docker compose --env-file "$root/prod.env" -p smarttour-prod -f compose.yml -f compose.monitoring.yml up -d --build --wait --wait-timeout 480)
}
if [[ ${1:-} == rollback ]]; then
  target=$(readlink -e "$root/previous")
else
  target=$PWD
fi
if ! launch "$target" || ! curl -fsS http://127.0.0.1:8766/health; then
  if [[ -d "$previous" ]]; then launch "$previous"; fi
  exit 1
fi
if [[ -d "$previous" && "$previous" != "$target" ]]; then ln -sfn "$previous" "$root/previous"; fi
ln -sfn "$target" "$root/current"
