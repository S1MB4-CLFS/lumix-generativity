#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f chain.cpp ]]; then exec bash ../reproduce.sh choice; fi
for x in routes detail window; do
    g++ -O3 -std=c++17 -fopenmp "$x.cpp" -o "$x"
    ./"$x" > "$x.csv"
done
python3 check.py
