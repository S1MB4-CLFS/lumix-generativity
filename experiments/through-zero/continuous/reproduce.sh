#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f chain.cpp ]]; then exec bash ../reproduce.sh continuous; fi
for name in screen impact replay disturb jitter; do
  g++ -std=c++17 -O3 -fopenmp "$name.cpp" -o "$name"
done
./screen 900 2100 2 2500 1 .22 > sweep.csv
for b in 1.389 1.528 1.589 1.7; do
  ./impact "$b" 10 1 2500 > "i${b/./}.csv"
done
for name in nominal tails stress; do
  python3 "$name.py" | ./replay "$name.bin" > "$name.csv"
done
./disturb > disturb.csv
./jitter 1 > jitter1.csv
./jitter 2 > jitter2.csv
python3 verify.py
