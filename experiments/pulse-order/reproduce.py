"""Recompute the order experiment and write CSV files under generated/."""
import csv
from itertools import permutations, product

import numpy as np

from model import DATA, grid, probe

GAPS = (210, 380, 780)
ORDERS = ["".join(p) for p in permutations("ABC")]
GRID_HEADER = ("first_ms second_ms third_ms load rpm drag P bound_ms q_bound "
               "E_bound_J q_after_1s q_after_2s q_after_4s E_after_4s_J")


def save(name, header, rows):
    with (DATA / f"{name}.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def original():
    settings = product(range(205, 216), range(375, 386), range(775, 786))
    jobs = [(*order, b, 443, 4, 1)
            for b, g in product([1.683, 1.700, 1.717], settings)
            for order in (g, g[::-1])]
    x = grid(jobs)
    save("fullgrid", GRID_HEADER, [(*p, *r) for p, r in zip(jobs, x)])
    # Fine-step rerun of each 29th pair, all corners and any failed pair.
    pairs = [i for i in range(0, len(jobs), 2) if i//2 % 29 == 0
             or all(abs(t-s) == 5 for t, s in zip(jobs[i], GAPS))
             or tuple(np.rint(x[i:i+2, 5])) != (19, 18)]
    ids = [i for first in pairs for i in (first, first+1)]
    fine = grid([jobs[i] for i in ids], steps=4)
    save("gridcheck", GRID_HEADER, [(*jobs[i], *r) for i, r in zip(ids, fine)])
    assert np.array_equal(np.rint(fine[:, 5]), np.rint(x[ids, 5]))

    settings = [(b, 443, 4, 1) for b in [.7, 1.4, 2.8] + [i/1000 for i in range(1550, 1851)]]
    settings += [(1.7, rpm, 4, 1) for rpm in range(410, 471)]
    settings += [(1.7, 443, c/100, 1) for c in range(360, 441)]
    settings += [(1.7, 443, 4, p/1000) for p in range(950, 1051)]
    jobs = [(*g, *s) for s in settings for g in (GAPS, GAPS[::-1])]
    save("limits", GRID_HEADER, [(*p, *r) for p, r in zip(jobs, grid(jobs, steps=2))])


def draws():
    rng = np.random.default_rng(734125)
    for k in range(128):
        offsets = rng.integers(-5, 6, size=3)
        while not offsets.any():
            offsets = rng.integers(-5, 6, size=3)
        gaps = np.array(GAPS) + offsets
        load = 1.70 * rng.uniform(.99, 1.01)
        for name, g in zip(ORDERS, permutations(gaps)):
            yield k, name, *g, load


def decode(traces, templates):
    # Signed distance to the two templates' bisecting plane, using motor data only.
    a, b = templates
    return (traces - (a+b)/2) @ ((b-a) / np.linalg.norm(b-a))


def trials():
    rows = list(draws())
    _, templates = probe([(*GAPS, 0, q) for q in (2, 3)], steps=4)
    save("templates", "ms quadrant2_mNm quadrant3_mNm", zip(range(2000), *templates))
    header = ("set order gap1 gap2 gap3 write_strength actual q_before max_error_before "
              "max_u max_excursion_q q_after max_error_after quadrant raw_score noisy_score predicted")
    for name, alpha, strength, steps in [
        ("main", .22, .8, 1), ("refinement", .22, .8, 4),
        ("weak", .22, .2, 1), ("original", 0, .8, 1)
    ]:
        subset = rows[:96] if steps == 4 else rows
        measurements, traces = probe([(*row[2:], 0) for row in subset], alpha, strength, steps)
        raw = decode(traces, templates)
        noise = np.random.default_rng(13421).normal(size=traces.shape)
        scores = decode(traces + noise, templates)
        save(name, header, (
            (*row, int("AB" in row[1]), *m, round(m[0]) % 4, a, s, int(s > 0))
            for row, m, a, s in zip(subset, measurements, raw, scores)
        ))
        if name == "main":
            np.savez_compressed(DATA / "motor.npz", motor_mNm=traces)
            control = traces[:96].copy()
        elif name == "refinement":
            assert np.max(abs(control - traces)) < .001
        print(name, len(subset), "simulations", flush=True)


def explore():
    # Recreate the selection screen separately from the held-out draws.
    candidates = [
        (225,460,1200), (230,460,1200), (240,480,1200), (225,520,900), (240,650,1450),
        (270,520,1200), (320,650,1500), (400,800,1600), (220,300,460), (240,300,480),
        (220,270,700), GAPS, (260,350,1050), (280,480,1440), (250,550,1650),
        (300,600,900), (250,500,1000), (225,475,775), (260,540,800), (230,710,1500)
    ]
    params = list(product(candidates, np.arange(120, 196) / 100))
    jobs = [(*p, b, 0) for g, b in params for p in permutations(g)]
    r, _ = probe(jobs, strength=0, quiet_ms=1250)
    classes = np.rint(r[:, 0]).astype(int).reshape(-1, 6) % 4
    save("discovery", "A B C load " + " ".join(ORDERS),
         [(*g, b, *q) for (g, b), q in zip(params, classes)])

    rng = np.random.default_rng(31237)
    candidates = list(zip(rng.integers(205, 480, 1200), rng.integers(485, 900, 1200),
                          rng.integers(905, 1600, 1200)))
    record = []
    for b in (1.4, 1.386, 1.414):
        jobs = [(*h, b, 443, 4, 1) for g in candidates for h in (g, g[::-1])]
        q = np.rint(grid(jobs)[:, 5]).astype(int).reshape(-1, 2)
        items = [(g, tuple(pair)) for g, pair in zip(candidates, q)]
        record.extend([(*g, b, *p) for g, p in items])
        if b == 1.4:
            reference = dict(items)
        candidates = [g for g, p in items if p[0] % 4 != p[1] % 4 and reference[g] == p]
        print("Middle screen", b, len(candidates), "survivors")
        if not candidates:
            break
    save("middle_scan", "A B C load q_forward q_reverse", record)


if __name__ == "__main__":
    original()
    trials()
    explore()
