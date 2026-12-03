#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# 写しを作る（--check は古くないか見るだけ）。koma の core/grid.js を contents/ui/code/core.js へ、weather/ を contents/bin へ
# koma の場所は KOMA=…（はじめは隣の ../koma。無ければ git clone https://github.com/nagata1634/koma ../koma）
set -euo pipefail
cd "$(dirname "$0")"
KOMA="${KOMA:-../koma}"
[ -x "$KOMA/koma" ] || { echo "koma が見つかりません: git clone https://github.com/nagata1634/koma ../koma（または KOMA=場所）" >&2; exit 1; }
for f in common advice cli weather jma open_meteo nws bright_sky met_norway; do
  to="contents/bin/$f.py"
  if [ "${1:-}" = --check ]; then cmp -s "weather/$f.py" "$to" || { echo "古い: $to（./build.sh）"; exit 1; }; else cp "weather/$f.py" "$to"; fi
done
"$KOMA/koma" core . ${1:-}
