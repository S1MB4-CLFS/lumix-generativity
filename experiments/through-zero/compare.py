"""Compare each replay to the recorded trials by key, ignoring OpenMP row order."""
import csv
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
KEYS = {
    'continuous': {
        'paired': 'strength nh alpha probe initial A B',
        'robustness': 'group',
        'disturb': 'nh initial early_probe gap_ms',
        'jitter1': 'id branch', 'jitter2': 'id branch',
    },
    'choice': {
        'routes': 'nh initial mode strength blocks',
        'window': 'nh initial command strength j1 j2 j3',
        'detail': 'nh initial command strength j1 j2 j3',
    },
    'hold': {
        'audit': 'nh B', 'bands': 'ms', 'bands4': 'ms',
        'clock': 'strength j1 j2 j3 initial',
        'compose': 'd1 d2 d3 initial', 'control': 'nh ms intervention',
        'repeat': 'nh delay cycle', 'stress': 'delay block j1 j2 j3'
    },
}


def indexed(path, keys):
    table = {}
    with path.open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            key = tuple(r[k] for k in keys.split())
            if key in table:
                raise ValueError(f'Duplicate key in {path.name} {key}')
            table[key] = r
    return table


def compare(folder):
    for name, keys in KEYS[folder.name].items():
        path = name + '.csv'
        actual = indexed(folder / path, keys)
        saved = indexed(ROOT / 'results' / path, keys)
        if actual.keys() != saved.keys():
            raise ValueError(f'Trial set changed in {name}')
        for key, row in saved.items():
            current = actual[key]
            if row.keys() != current.keys():
                raise ValueError(f'Columns changed in {name}')
            for field, value in row.items():
                other = current[field]
                if value == other:
                    continue
                # Discrete labels, including phase strings with leading zeros, are exact.
                if any(c in value for c in '.eE') and field not in keys.split():
                    try:
                        if math.isclose(float(value), float(other), abs_tol=1e-6, rel_tol=1e-7):
                            continue
                    except ValueError:
                        pass
                raise ValueError(f'{name} trial {key} {field} changed from {value} to {other}')
        print(f'{len(saved)} rows match {path}')


if __name__ == '__main__':
    compare(Path(sys.argv[1]).resolve())
