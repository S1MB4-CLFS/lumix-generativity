"""Build and call the local RK4 solver. Simulation arrays are never committed."""
import ctypes as ct
from pathlib import Path
import subprocess

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "generated"
DATA.mkdir(exist_ok=True)
LIB = DATA / "chain.so"
SOURCE = ROOT / "chain.cpp"
if not LIB.exists() or SOURCE.stat().st_mtime_ns > LIB.stat().st_mtime_ns:
    subprocess.run(["g++", "-O3", "-Wall", "-Wextra", "-std=c++17", "-fopenmp",
                    "-fPIC", "-shared", str(SOURCE), "-o", str(LIB)], check=True)
solver = ct.CDLL(str(LIB))
array = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
solver.grid.argtypes = [array, ct.c_int, array, ct.c_int]
solver.stream.argtypes = [array, ct.c_int, array, array, ct.c_double, ct.c_double,
                          ct.c_int, ct.c_int]
solver.grid.restype = solver.stream.restype = None


def inputs(rows, columns):
    x = np.ascontiguousarray(rows, dtype=float)
    if x.ndim != 2 or x.shape[1] != columns or not np.isfinite(x).all():
        raise ValueError("Invalid solver inputs")
    gaps = x[:, :3]
    if (gaps < 200).any() or (gaps != np.rint(gaps)).any():
        raise ValueError("Each start interval must be an integer of at least 200 ms")
    return x


def grid(rows, steps=1):
    x = inputs(rows, 7)
    results = np.zeros((len(x), 7))
    solver.grid(x, len(x), results, steps)
    assert (results[:, 0] >= 0).all()
    assert (results[:, 2] < .19 * x[:, 6]).all()
    assert (np.rint(results[:, 1]) == np.rint(results[:, 5])).all()
    return results


def probe(rows, alpha=.22, strength=.8, steps=1, quiet_ms=12000):
    x = inputs(rows, 5)
    results = np.zeros((len(x), 6))
    traces = np.zeros((len(x), 2000 if strength else 0))
    solver.stream(x, len(x), results, traces, alpha, strength, steps, quiet_ms)
    return results, traces
