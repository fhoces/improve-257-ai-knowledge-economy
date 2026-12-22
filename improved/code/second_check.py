"""Checks added by the second agent on 22 December 2026, after the build. Run: python3 code/second_check.py
It covers what the figures never use: the third autonomous case (R3), the second non-autonomous case (Type 2a), and other
helping costs below h0 = 3/4, the range the paper studies. It also shows that item 1 of Proposition 6 does not rest on the
amount of compute we chose. Writes output/second_check.txt."""
import os
from math import sqrt

import numpy as np

import model as M

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "second_check.txt")
Z = np.linspace(0, 1, 401)
L = []


def check(name, ok, detail):
    L.append(f"[{'pass' if ok else 'FAIL'}] {name}: {detail}")


def best_profit(eq):
    """Largest profit any possible firm could make at the computed prices (profit equations, page 12)."""
    h, x, r = eq.h, eq.zai, eq.r
    w = np.array([eq.w(z) for z in Z])
    z, v = Z[:-1], w[:-1]
    pair = Z[None, :] - v[:, None] - w[None, :] * h * (1 - z[:, None])
    pair[z[:, None] > Z[None, :]] = -np.inf
    out = [(Z - w).max(), pair.max(), (x - v - r * h * (1 - z))[z <= x].max()]
    if r > 0:
        out.append((Z - r - w * h * (1 - x))[Z >= x].max())
    return max(out)


# 1. Every case of the equilibrium, for helping costs below h0
seen, failed, prof, bal, gam, r3 = {}, [], 0.0, 0.0, 0.0, 0.0
for h in (0.3, 0.5, 0.7, 0.74, 0.745, 0.749):
    zc = M.pre_ai_no_I(h).b
    for x in np.linspace(0.05, 0.97, 24):
        reg, g = M.region(h, x)
        printed = x * (2 - x) / (2 * (1 - x)) - 2 * x if x <= zc else 1 / h + 1 - 2 * x - sqrt((1 - x) * (2 + h - h * x) / h)
        gam = max(gam, abs(g - printed))
        for solve in (M.autonomous, M.non_autonomous):
            try:
                eq = solve(h, float(x))
            except ValueError:
                failed.append(f"{solve.__name__}(h={h}, AI {x:.2f})")
                continue
            seen[eq.case] = seen.get(eq.case, 0) + 1
            prof = max(prof, best_profit(eq))
            bal = max(bal, abs(M.output(eq, 20.0)[0] - M.labor_income(eq) - 20.0 * eq.r))
        if reg == "R3":
            eq = M.autonomous(h, float(x))
            a, b = (1 - x) / (1 - h * x), (1 - h * x) / (2 * h)
            zb = 1 - a + b                    # Lemma 4.1 prints 1 + a + b, which is above 1
            r3 = max(r3, abs(eq.pair.a - (1 - a - b)), abs(eq.pair.b - zb),
                     *(abs(eq.w(z) - (1 - h * zb * (1 - zb / 2) - (1 - z) * (1 - h * zb) + h * z * z / 2)) for z in np.linspace(eq.pair.a + 1e-9, zb, 20)),
                     *(abs(eq.w(z) - (1 - zb + 1 / h - sqrt((1 - zb) ** 2 + 2 * (1 - z) / h))) for z in np.linspace(x + 1e-9, 1, 20)))
check("every case is solved", not failed, f"{len(failed)} not solved" + (": " + "; ".join(failed[:4]) if failed else ""))
check("all cases are met", len(seen) == 6, ", ".join(f"{k} {v}" for k, v in sorted(seen.items())))
check("no firm can make a profit in any of them", prof < 1e-8, f"largest profit {prof:.1e}")
check("output equals labor income plus compute income", bal < 1e-7, f"largest gap {bal:.1e}")
check("the functions that choose the autonomous case equal the closed forms on appendix page 30", gam < 1e-9, f"largest gap {gam:.1e}")
check("R3 equals Lemma 4.1 with one sign changed in the upper cutoff", r3 < 1e-8, f"largest gap {r3:.1e}")

# 2. Item 1 of Proposition 6 without our amount of compute. Output with autonomous AI rises by zAI per unit of compute, so
# the smallest gap is at the smallest amount that the equilibrium can use, with none left for independent production.
for x in (0.425, 0.85):
    a, n = M.autonomous(0.5, x), M.non_autonomous(0.5, x)
    least = -M.output(a, 0.0)[1]
    gap = M.output(a, least)[0] - M.output(n, least)[0]
    check(f"AI {x}: output is higher with autonomous AI for every amount of compute the equilibrium allows", gap > 0, f"smallest gap {gap:.4f}, at compute {least:.4f}")

L.append(f"Checks failed: {sum(t.startswith('[FAIL') for t in L)} of {len(L)}.")
open(OUT, "w").write("\n".join(L) + "\n")
print("\n".join(L))
