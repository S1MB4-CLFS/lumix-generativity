#!/usr/bin/env bash
# The original C++ drivers write raw data beside their executables.
# Isolate each replay in a disposable directory and use the shared solver.
set -euo pipefail
cd "$(dirname "$0")"
if (( $# == 0 )); then set -- continuous choice hold; fi
for study in "$@"; do
    case "$study" in
        continuous|choice|hold) ;;
        *) echo "Choose continuous, choice or hold" >&2; exit 2 ;;
    esac
done
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for study in "$@"; do
    echo "Replaying $study"
    dir="$work/$study"
    cp -R "$study" "$dir"
    cp ../pulse-order/chain.cpp "$dir/"
    bash "$dir/reproduce.sh"
    python3 compare.py "$dir"
    if [[ -n ${LUMIX_OUTPUT:-} ]]; then
        mkdir -p "$LUMIX_OUTPUT/$study"
        cp "$dir"/*.csv "$LUMIX_OUTPUT/$study/"
    fi
done
