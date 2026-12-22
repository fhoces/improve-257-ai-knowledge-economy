"""Second method, sharing no code with model.py: the equilibrium is the allocation that maximizes output
(Propositions 1, 2 and 6). A linear program picks it for N knowledge types of equal mass, using only the technology of
pages 11 to 14; the shadow prices of the types are the wages and the shadow price of compute is the rental rate.
Tolerances fixed before the first run: median wage gap 0.005, output gap 0.2 percent, rental rate gap 0.005.
Run after run_all.py: it reads the tables in output/."""
import csv
import os

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")
N, MU = 200, 3.0


def solve(h, x=None, auto=True):
    z = (np.arange(N) + .5) / N
    val, r, c, a = [], [], [], []
    col = 0

    def add(v, use):
        nonlocal col
        val.append(v)
        for row, amt in use:
            r.append(row); c.append(col); a.append(amt)
        col += 1
    for i in range(N):
        add(z[i], [(i, 1)])                                                    # human alone
        for j in range(i + 1, N):
            add(z[j], [(i, 1), (j, h * (1 - z[i]))])                           # worker i helped by solver j
        if x is not None and z[i] <= x:
            add(x, [(i, 1), (N, h * (1 - z[i]))])                              # worker i helped by AI
        if x is not None and auto and z[i] >= x:
            k = 1 / (h * (1 - x)); add(k * z[i], [(i, 1), (N, k)])             # solver i helping AI workers
    if x is not None:
        add(x if auto else 0.0, [(N, 1)])                                      # AI alone, or idle
    rows = N + (x is not None)
    b = np.full(rows, 1 / N)
    if x is not None:
        b[N] = MU
    s = linprog(-np.array(val), A_eq=coo_matrix((a, (r, c)), shape=(rows, col)).tocsr(), b_eq=b, method="highs")
    assert s.status == 0, s.message
    y = -s.eqlin.marginals
    return z, y[:N], (y[N] if x is not None else 0.0), -s.fun


import json
acc = json.load(open(os.path.join(OUT, "results.json")))["accounts"]
cases = [("no AI", "pre_ai_h0500", (.5,), acc["no AI"]["output"], 0.0)]
for x, t in ((.425, "0425"), (.85, "085")):
    cases.append((f"autonomous {x}", "autonomous_" + t, (.5, x, True), acc[str(x)]["output autonomous (mu=3)"], x))
    cases.append((f"non-autonomous {x}", "non_autonomous_" + t, (.5, x, False), acc[str(x)]["output non-autonomous"], 0.0))
L = []
for name, f, arg, y0, r0 in cases:
    z, w, r, y = solve(*arg)
    d = list(csv.DictReader(open(os.path.join(OUT, f + ".csv"))))
    m = np.interp(z, [float(q["knowledge"]) for q in d], [float(q["wage"]) for q in d])
    g = np.abs(w - m)
    ok = np.median(g) < .005 and abs(y / y0 - 1) < .002 and abs(r - r0) < .005
    L.append(f"[{'pass' if ok else 'FAIL'}] {name}: maximum output {y:.5f} against {y0:.5f}; labor income {w.mean():.5f}; rental rate {r:.4f} against {r0:.4f}; wage gap median {np.median(g):.5f}, largest {g.max():.4f} at knowledge {z[g.argmax()]:.3f}")
open(os.path.join(OUT, "lp_check.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
