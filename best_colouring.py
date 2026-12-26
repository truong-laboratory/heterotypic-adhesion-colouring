"""The best colouring that a simulation's final contacts allow (Figure 4).

    python best_colouring.py results/strength-d30-01 [--seconds 150]

The cells, their contacts and the number of cells of each type are held fixed. Only which cell has which type changes,
to leave the least contact area between cells of one type. It is solved as an integer program with HiGHS, through SciPy.
"""
import argparse
import csv
import os

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix


def read(folder, name):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def best(types, contacts, seconds):
    """types {cell: type}, contacts {(cell, cell): area}: the shares of like contact, simulated and best, and whether the best is proved"""
    cells, kinds, pairs = sorted(types), sorted(set(types.values())), list(contacts)
    area = np.array([contacts[p] for p in pairs])
    place = {cell: i for i, cell in enumerate(cells)}
    n, k, m = len(cells), len(kinds), len(pairs)
    simulated = sum(a for (x, y), a in contacts.items() if types[x] == types[y])

    # variables: cell i has type t (n * k of them), then contact e is between like cells (m)
    cost = np.concatenate([np.zeros(n * k), area])
    rows = lil_matrix((n + k + m * k, n * k + m))
    low, high = np.full(rows.shape[0], -np.inf), np.ones(rows.shape[0])
    for i in range(n):                                   # each cell has one type
        rows[i, i * k:(i + 1) * k] = 1
        low[i] = 1
    for t in range(k):                                   # each type keeps its number of cells
        rows[n + t, t:n * k:k] = 1
        low[n + t] = high[n + t] = sum(v == kinds[t] for v in types.values())
    for e, (x, y) in enumerate(pairs):                   # two touching cells of one type make a like contact
        for t in range(k):
            r = n + k + e * k + t
            rows[r, place[x] * k + t] = rows[r, place[y] * k + t] = 1
            rows[r, n * k + e] = -1
    whole = np.concatenate([np.ones(n * k), np.zeros(m)])
    answer = milp(cost, integrality=whole, bounds=Bounds(0, 1),
                  constraints=[LinearConstraint(rows.tocsr(), low, high), LinearConstraint(cost.reshape(1, -1), -np.inf, simulated + 1e-6)],
                  options={"time_limit": seconds, "mip_rel_gap": 1e-6})
    found = None if answer.x is None else answer.fun / area.sum()
    return simulated / area.sum(), found, answer.status == 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folders", nargs="+")
    p.add_argument("--seconds", type=float, default=150, help="time limit of each solution")
    a = p.parse_args()
    for folder in a.folders:
        types = {int(r["cell"]): r["type"] for r in read(folder, "cells.csv")}
        contacts = {(int(r["cell_1"]), int(r["cell_2"])): float(r["area"]) for r in read(folder, "contacts.csv")}
        simulated, found, proved = best(types, contacts, a.seconds)
        print("%s: like-contact share %.4f, best %s" % (os.path.basename(os.path.normpath(folder)), simulated,
              "not found in the time" if found is None else "%.4f (%s)" % (found, "proved" if proved else "not proved")))
