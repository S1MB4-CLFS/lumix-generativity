#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f chain.cpp ]]; then exec bash ../reproduce.sh hold; fi
for name in scout audit repeat bands control compose stress clock early; do
    g++ -std=c++17 -O3 -fopenmp "$name.cpp" -o "$name"
    ./"$name" > "$name.csv"
done
./bands 4 > bands4.csv
python3 check.py
