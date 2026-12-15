"""Check regenerated results, including a second solver and a blinded motor decoder."""
import argparse
import csv
from itertools import product
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "generated"
ORDERS = ("ABC", "ACB", "BAC", "BCA", "CAB", "CBA")


def read(name):
    with (DATA / f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


def independent(gaps, alpha, strength):
    """DOP853 in 23 angle differences and 24 speed errors, with steps split at edges."""
    def rhs(_, state):
        angles, speeds = state[:23], state[23:]
        torque = 400*np.sin(4*angles) - 4*np.diff(speeds)
        d = angles[-1]
        u = .5*(1-np.cos(4*d))
        if .02 < u < .35 and alpha:
            s, w = np.pi*(u-.02)/.33, d-np.pi/6
            torque[-1] += 400*alpha*16*np.sin(s)**3/(3*np.sqrt(3))*(
                np.sin(4*d)*np.cos(s)*np.cos(w)-.33/(8*np.pi)*np.sin(s)*np.sin(w))
        out = np.empty(47)
        out[:23] = -np.diff(speeds)
        out[23] = -40*speeds[0]-torque[0]
        out[24:46] = -np.diff(torque)
        out[-1] = torque[-1]-400*load*(1+speeds[-1]/(443*np.pi/30))
        return out

    options = dict(method="DOP853", rtol=2e-10, atol=2e-12)
    x = np.zeros(47)
    for quiet in [(ms-200)/1000 for ms in gaps] + [12.]:
        for duration, load in ((.2, 1.7), (quiet, 0)):
            sol = solve_ivp(rhs, [0, duration], x, **options)
            assert sol.success
            x = sol.y[:, -1]
    q = x[22]*2/np.pi
    trace = []
    for duration, load in ((.1, strength), (1.9, 0)):
        sol = solve_ivp(rhs, [0, duration], x, dense_output=True, **options)
        assert sol.success
        x = sol.y[:, -1]
        trace.extend(-40*sol.sol(np.arange(round(1000*duration))/1000)[23])
    return round(q), np.array(trace)


def check_grid():
    rows = read("fullgrid")
    assert len(rows) == 7986
    records = []
    pairs = product((1.683, 1.7, 1.717), range(205,216), range(375,386), range(775,786))
    for (load, a,b,c), first, last in zip(pairs, rows[::2], rows[1::2]):
        for row, gaps, q in [(first,(a,b,c),19), (last,(c,b,a),18)]:
            assert tuple(int(row[k+"_ms"]) for k in ("first","second","third")) == gaps
            assert float(row["load"]) == load
            assert 0 <= float(row["bound_ms"]) <= 620 and float(row["E_bound_J"]) < .19
            assert round(float(row["q_bound"])) == round(float(row["q_after_4s"])) == q
        records.append([load,a,b,c,19,18,first["bound_ms"],last["bound_ms"]])
    fine = read("gridcheck")
    assert len(fine) == 322
    assert [round(float(r["q_after_4s"])) for r in fine] == [19,18]*161
    limits = read("limits")
    for load, expected in [(.7,0), (1.4,7), (2.8,24), (1.75,19)]:
        assert [round(float(r["q_after_4s"])) for r in limits if float(r["load"]) == load] == [expected]*2
    print("Original chain", len(records), "pairs. Verified grid, bound, fine step and controls.")
    return records


def check_decoder():
    main, original, weak = (read(n) for n in ("main","original","weak"))
    for name, rows in (("main",main), ("original",original), ("weak",weak)):
        assert len(rows) == 768
        assert all(round(float(r["q_before"])) == round(float(r["q_after"])) for r in rows)
        for i, r in enumerate(rows):
            assert r["order"] == ORDERS[i%6] and int(r["set"]) == i//6
            assert int(r["actual"]) == ("AB" in r["order"])
            assert int(r["predicted"]) == (float(r["noisy_score"]) > 0)
            for key in ("gap1","gap2","gap3","write_strength"):
                assert r[key] == main[i][key]
        correct = np.array([r["actual"] == r["predicted"] for r in rows])
        y = np.array([r["actual"] == "1" for r in rows])
        balanced = (correct[y].mean() + correct[~y].mean())/2
        print(name, correct.sum(), "correct. Balanced accuracy", balanced)
        if name == "main":
            by_set = correct.reshape(-1,6)
            assert by_set.sum(axis=0).tolist() == [128,84,108,97,128,127]
            assert balanced == .90625 and by_set.all(axis=1).sum() == 53
        else:
            assert balanced == .5
    fine = read("refinement")
    assert len(fine) == 96
    assert all(a["quadrant"] == b["quadrant"] for a,b in zip(fine, main))

    # Independently reconstruct the decision from saved traces by squared distance.
    templates = np.loadtxt(DATA / "templates.csv", delimiter=",", skiprows=1)[:,1:].T
    with np.load(DATA / "motor.npz") as archive:
        traces = archive["motor_mNm"]
    observed = traces + np.random.default_rng(13421).normal(size=traces.shape)
    distances = [np.sum((observed - t)**2, axis=1) for t in templates]
    assert np.array_equal(distances[1] < distances[0], [int(r["predicted"]) for r in main])
    keys = "set order gap1 gap2 gap3 write_strength actual quadrant predicted".split()
    return [[*(r[k] for k in keys), u["predicted"], v["predicted"]]
            for r,u,v in zip(main, original, weak)]


def publish(filename, header, rows, write):
    path = ROOT / "results" / filename
    if write:
        with path.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([header.split(), *rows])
    with path.open() as f:
        assert list(csv.reader(f)) == [header.split(), *[list(map(str,r)) for r in rows]], path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh tracked CSV summaries")
    args = parser.parse_args()
    grid = check_grid()
    trials = check_decoder()
    for alpha, strength in [(0,.8), (.22,.2), (.22,.8)]:
        q, x = independent((210,380,780), alpha, strength)
        p, y = independent((780,380,210), alpha, strength)
        assert (q,p) == (19,18)
        peak = max(abs(x-y))
        expected = 2.61633623 if alpha and strength == .8 else 0
        assert abs(peak-expected) < 1e-6
        print("DOP853", alpha, strength, q, p, peak)
    publish("grid.csv", "load A_ms B_ms C_ms forward_q reverse_q forward_bound_ms reverse_bound_ms",
            grid, args.write)
    publish("trials.csv", "set order gap1 gap2 gap3 write_strength actual quadrant predicted "
            "original_predicted weak_predicted", trials, args.write)
