#!/usr/bin/env bash
# Długi trening w bezpieczny sposób: na kopii kodu i z limitem czasu.
#
# Procesy oceny wczytują kod z dysku w trakcie treningu, więc zmiana w src/
# mogłaby go zepsuć. Dlatego trening działa na kopii w runs/<nazwa>/code.
#
# Użycie: scripts/train.sh <nazwa> <limit_minut> [opcje wirus.rl.train]
set -euo pipefail
cd "$(dirname "$0")/.."
name=$1
limit=$2
shift 2
run="runs/$name"
mkdir -p "$run"
rm -rf "$run/code"
cp -r src "$run/code"
# Po limicie trening dostaje sygnał, kończy rundę i zapisuje model.
# Jeśli nie zareaguje w 5 minut, zostaje zamknięty na siłę.
PYTHONPATH="$PWD/$run/code" timeout --kill-after=5m "${limit}m" \
    .venv/bin/python -m wirus.rl.train --name "$name" "$@" >> "$run/log.txt" 2>&1
