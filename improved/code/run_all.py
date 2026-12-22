"""One command: python3 code/run_all.py. Solves the equilibria, writes the tables, the figures and output/checks.txt."""
import csv
import json
import os
from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq, fsolve

import closed_forms as cf
import model as M

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")
os.makedirs(OUT, exist_ok=True)
H, HB, BASIC, ADV, MU = 0.5, 0.8125, 0.425, 0.85, 3.0      # figure notes; MU is our choice (out/choices.tsv, C2)
Z = np.linspace(0, 1, 1001)
lines, fails, results = [], [], {}


def check(name, ok, detail=""):
    lines.append(f"[{'pass' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))
    if not ok:
        fails.append(name)


def head(t):
    lines.append("\n" + t)


def target(tid, name, value, printed):
    d = Decimal(printed)
    r = Decimal(repr(float(value))).quantize(d, rounding=ROUND_HALF_UP)
    results[tid] = {"what": name, "printed": printed, "ours": float(value), "match": r == d}
    check(f"{tid} {name}", r == d, f"printed {printed}, ours {value:.6f}")


def curve(eq):
    return np.array([eq.w(z) for z in Z])


def shape(name, eq, w, strict=True):
    step = max(abs(s0[3](s0[2]) - s1[3](s1[1])) for s0, s1 in zip(eq.segments, eq.segments[1:]))
    check(f"{name}: wage continuous at the cutoffs", step < 1e-8, f"largest jump {step:.1e}")
    d = np.diff(w)
    check(f"{name}: wage {'strictly ' if strict else 'weakly '}increasing", d.min() > (1e-9 if strict else -1e-9), f"smallest step {d.min():.2e}")
    check(f"{name}: wage convex", np.diff(d).min() > -1e-8, f"smallest second difference {np.diff(d).min():.1e}")


def no_deviation(name, eq, w):
    """Largest profit any possible firm could make at these prices (page 12). Zero in an equilibrium."""
    h, x, r = eq.h, eq.zai, eq.r
    z, s = Z[:-1], Z
    best = {"one human": (Z - w).max()}
    pi = (s[None, :] - w[:-1, None]) - w[None, :] * h * (1 - z[:, None])      # nA profit per worker
    pi[z[:, None] > s[None, :]] = -np.inf
    best["human workers and solver"] = pi.max()
    if x is not None:
        k = z <= x
        best["AI solver"] = (x - w[:-1][k] - r * h * (1 - z[k])).max()
        if r > 0:
            k = s >= x
            best["AI workers"] = ((s[k] - r) - w[k] * h * (1 - x)).max()
            best["AI alone"] = x - r
    m = max(best.values())
    check(f"{name}: no firm can make a profit", m < 1e-8, f"largest profit {m:.1e}")


def save(name, eq, w):
    with open(os.path.join(OUT, name + ".csv"), "w", newline="") as f:
        c = csv.writer(f)
        c.writerow(["knowledge", "occupation", "match", "wage"])
        for z, y in zip(Z, w):
            m = eq.match(z)
            c.writerow([f"{z:.3f}", eq.occ(z), "" if m != m else f"{m:.6f}", f"{y:.6f}"])


pre, preb = M.pre_ai(H), M.pre_ai(HB)
aut = {x: M.autonomous(H, x) for x in (BASIC, ADV)}
non = {x: M.non_autonomous(H, x) for x in (BASIC, ADV)}
W = {"pre": curve(pre), "preb": curve(preb)}
for x in (BASIC, ADV):
    W["a", x], W["n", x] = curve(aut[x]), curve(non[x])
save("pre_ai_h0500", pre, W["pre"]); save("pre_ai_h08125", preb, W["preb"])
for x, t in ((BASIC, "0425"), (ADV, "085")):
    save("autonomous_" + t, aut[x], W["a", x]); save("non_autonomous_" + t, non[x], W["n", x])

head("1. Printed values (match rule, part 1)")
target("T1", "no AI, h = 1/2, wage at 1", pre.w(1), "1.58")
target("T2", "no AI, h = 1/2, wage at 0", pre.w(0), "0.36")
target("T3", "no AI, h = 0.8125, wage at 1", preb.w(1), "1.23")
target("T4", "no AI, h = 0.8125, wage at 0", preb.w(0), "0.13")
target("T5", "h0", M.h0(), "0.75")
target("T6", "autonomous, AI 0.425, wage at 1", aut[BASIC].w(1), "2")
target("T7", "autonomous, AI 0.425, wage at 0", aut[BASIC].w(0), "0.267")
target("T8", "autonomous, AI 0.85, wage at 1", aut[ADV].w(1), "2")
target("T9", "autonomous, AI 0.85, wage at 0", aut[ADV].w(0), "0.425")
check("T6 and T8 are exactly 2, T5 exactly 3/4", max(abs(aut[BASIC].w(1) - 2), abs(aut[ADV].w(1) - 2), abs(M.h0() - .75)) < 1e-9)
target("T10a", "non-autonomous, AI 0.425, wage at 0 (label z_AI)", non[BASIC].w(0), "0.425")
target("T10b", "non-autonomous, AI 0.85, wage at 0 (label z_AI)", non[ADV].w(0), "0.85")

head("2. Proposition 6 in both panels of Figure 9 (match rule, part 2)")
li0 = M.labor_income(pre)
acc = {"no AI": {"labor income": li0, "output": M.output(pre)[0]}}
for x in (BASIC, ADV):
    a, b, p = W["a", x], W["n", x], W["pre"]
    ya, la = M.output(aut[x], MU)
    yn, ln = M.output(non[x], MU)
    lia, lin = M.labor_income(aut[x]), M.labor_income(non[x])
    acc[str(x)] = {"output autonomous (mu=3)": ya, "output non-autonomous": yn, "labor income autonomous": lia,
                   "labor income non-autonomous": lin, "idle compute non-autonomous (mu=3)": ln}
    t = f"AI {x}"
    check(f"{t}, AI is used (AI knowledge above the no-AI wage at 0)", x > pre.w(0) and non[x].cut("Wa") is not None, f"{x} against {pre.w(0):.4f}")
    check(f"{t}, item 1: output higher with autonomous than non-autonomous AI", ya > yn, f"{ya:.4f} against {yn:.4f} (mu = 3)")
    lose = b < p - 1e-9
    check(f"{t}, item 2: non-autonomous AI creates losers", lose.any(), f"knowledge {Z[lose].min():.3f} to {Z[lose].max():.3f}; largest loss {(p-b).max():.4f}")
    ok3 = b > np.maximum(p, a)
    e3 = Z[np.argmin(ok3)] if not ok3.all() else 1.0
    check(f"{t}, item 3: near 0 the non-autonomous wage is the highest, strictly", ok3[0] and ok3[1], f"up to knowledge {e3:.3f}; at 0: {b[0]:.4f} against {p[0]:.4f} (no AI) and {a[0]:.4f} (autonomous)")
    ok4 = b < a
    e4 = Z[len(Z) - np.argmin(ok4[::-1])] if not ok4.all() else 0.0
    check(f"{t}, item 4: near 1 the autonomous wage is above the non-autonomous one, strictly", ok4[-1] and ok4[-2], f"from knowledge {e4:.3f}; at 1: {a[-1]:.4f} against {b[-1]:.4f}")
    check(f"{t}, labor income is higher with AI than without (page 25 for autonomous AI)", min(lia, lin) > li0, f"autonomous {lia:.4f}, non-autonomous {lin:.4f}, no AI {li0:.4f}")
    # The first run tested the plan's reading of "maximizes labor income" (highest across AI types). It failed at 0.425.
    # Lemma 2.7 (appendix page 21) compares allocations inside the non-autonomous economy; lp_check.py tests that.
    lines.append(f"[note] {t}, labor income is {'higher' if lin > lia else 'LOWER'} with non-autonomous than with autonomous AI. The paper makes no claim on this comparison (README, reading of Proposition 6).")
    check(f"{t}, output: autonomous > non-autonomous > no AI", ya > yn > acc["no AI"]["output"])
    check(f"{t}, compute is above the bound of footnote 14", MU > M.compute_bound(H, x), f"{MU} against {M.compute_bound(H, x):.4f}")
    mus = [M.compute_bound(H, x), 3, 5, 10]
    lines.append("       output gap, autonomous minus non-autonomous, by compute: " + ", ".join(f"mu={u:.3f}: {M.output(aut[x], u)[0]-M.output(non[x], u)[0]:.4f}" for u in mus))
    check(f"{t}, page 29: people just below the AI's knowledge use a human's help", non[x].cut("Wa")[1] < x and non[x].occ(x - 1e-3) == "Wp", f"help from AI ends at {non[x].cut('Wa')[1]:.4f}")

head("3. The solutions are equilibria")
for name, eq, w in [("no AI, h = 1/2", pre, W["pre"]), ("no AI, h = 0.8125", preb, W["preb"])] + \
        [(f"autonomous {x}", aut[x], W["a", x]) for x in aut] + [(f"non-autonomous {x}", non[x], W["n", x]) for x in non]:
    lines.append(f"  {name}: {eq.case}; " + ", ".join(f"{s[0]} [{s[1]:.6f}, {s[2]:.6f}]" for s in eq.segments))
    shape(name, eq, w, strict=not name.startswith("non"))
    no_deviation(name, eq, w)
    p = eq.pair
    gap = abs((M.H(p.b, eq.h) - M.H(p.a, eq.h)) - (p.s1 - p.s0))
    check(f"{name}: solver time asked equals solver time available", gap < 1e-10, f"gap {gap:.1e}")
    mu = MU if eq.zai is not None else 0.0
    y, left = M.output(eq, mu)
    inc = M.labor_income(eq) + mu * eq.r
    check(f"{name}: output equals labor income plus compute income", abs(y - inc) < 1e-8, f"{y:.6f} and {inc:.6f}")
    check(f"{name}: compute used is below the supply", left >= 0, f"left {left:.4f}") if mu else None
check("h = 0.8125: independent producers earn their knowledge", all(abs(preb.w(z) - z) < 1e-12 for z in Z if preb.occ(z) == "I") and preb.cut("I") is not None)
for x in (BASIC, ADV):
    check(f"autonomous {x}: wage at the AI's knowledge equals that knowledge", abs(aut[x].w(x) - x) < 1e-9)

head("4. The root searches")
zc = pre.pair.b
def signs(f, lo, hi):
    v = np.array([f(t) for t in np.linspace(lo, hi, 400)])
    return int((np.diff(np.sign(v)) != 0).sum())
z1, z2 = aut[BASIC].pair.s0, aut[ADV].pair.a
for name, f, lo, hi, sol in [
    ("autonomous 0.425, z1", lambda t: M.r1_gap(t, H, BASIC), BASIC, 1 - M.H(BASIC, H), z1),
    ("autonomous 0.85, z2", lambda t: M.r2_gap(t, H, ADV), 0.0, ADV - 1e-4, z2),
    ("non-autonomous 0.425, lower cutoff", lambda t: M.type1a_gap(t, H, BASIC), 0.0, BASIC, non[BASIC].cut("Wa")[1]),
    ("non-autonomous 0.85, lower cutoff", lambda t: M.type1a_gap(t, H, ADV), 0.0, ADV, non[ADV].cut("Wa")[1])]:
    k = signs(f, lo, hi)
    starts = [lo + q * (hi - lo) for q in (0.1, 0.5, 0.9)]
    sols = [float(fsolve(lambda v: f(float(np.clip(v[0], lo, hi))), [s], xtol=1e-12)[0]) for s in starts]
    check(f"{name}: one root, same from three starts", k == 1 and max(abs(s - sol) for s in sols) < 1e-6, f"{sol:.6f}; sign changes {k}; starts give " + ", ".join(f"{s:.6f}" for s in sols))

head("5. Against the closed forms printed in the Online Appendix")
for name, w, f in [("Lemma 3.1, h = 1/2", W["pre"], lambda z: cf.pre_ai(z, H)), ("Lemma 3.1, h = 0.8125", W["preb"], lambda z: cf.pre_ai(z, HB)),
                   ("Lemma 4.1, AI 0.425", W["a", BASIC], lambda z: cf.autonomous_r1(z, H, BASIC)),
                   ("Lemma 4.1, AI 0.85, with the paper's wage for those helped by AI", W["a", ADV], lambda z: cf.autonomous_r2(z, H, ADV))]:
    g = max(abs(f(z) - y) for z, y in zip(Z, w))
    check(name, g < 1e-7, f"largest gap {g:.1e}")
lines.append(f"       As printed in Lemma 4.1, the wage at 0 with AI 0.85 would be {cf.autonomous_r2(0, H, ADV, 'appendix'):.5f}, against 0.425 on the axis of Figure 4(b).")

head("6. Other statements of the paper")
A, D = aut[BASIC], aut[ADV]
top = lambda eq: max(s[2] for s in eq.segments if s[0] in ("Wa", "Wp"))
bot = lambda eq: min(s[1] for s in eq.segments if s[0] in ("Sp", "Sa"))
check("Proposition 3, basic AI: fewer workers, more solvers", top(A) < zc and bot(A) < zc, f"workers end at {top(A):.3f}, solvers start at {bot(A):.3f}, no AI {zc:.4f}")
check("Proposition 3, advanced AI: more workers, fewer solvers", top(D) > zc and bot(D) > zc, f"both {top(D):.3f}")
check("Proposition 4, basic AI: workers who stay workers get a less knowledgeable solver", all(A.pair.m(z) < pre.pair.m(z) for z in Z if z <= BASIC))
def boss(eq, z):
    return eq.zai if eq.occ(z) == "Wa" else eq.pair.m(z)
ez = pre.pair.e(ADV)
check("Proposition 4, advanced AI: better solver below e(z_AI), worse above", all((boss(D, z) > pre.pair.m(z)) == (z < ez) for z in Z if z <= zc and abs(z - ez) > 1e-3), f"e(z_AI) = {ez:.4f}")
wk = lambda eq, z: eq.zai if eq.occ(z) == "Sa" else eq.pair.e(z)
check("Proposition 4, basic AI: solver teams larger if e(z) < z_AI, smaller if above", all((wk(A, z) > pre.pair.e(z)) == (pre.pair.e(z) < BASIC) for z in Z if z > zc + 1e-3 and abs(pre.pair.e(z) - BASIC) > 1e-3))
check("Proposition 4, advanced AI: solver teams larger", all(wk(D, z) > pre.pair.e(z) for z in Z if z > ADV))
for x in (BASIC, ADV):
    check(f"page 25, AI {x}: the person at the AI's knowledge loses", aut[x].w(x) < pre.w(x), f"{aut[x].w(x):.4f} against {pre.w(x):.4f}")
    check(f"page 25, AI {x}: winners at the top", W["a", x][-1] > W["pre"][-1])
check("page 25, AI 0.425: no winners at the bottom", not (W["a", BASIC] > W["pre"])[Z <= BASIC].any())
check("page 25, AI 0.85: winners at the bottom", W["a", ADV][0] > W["pre"][0], f"up to knowledge {Z[np.argmin(W['a', ADV] > W['pre'])]:.3f}")
zbar = brentq(lambda x: M.autonomous(H, x).w(0) - pre.w(0), 0.05, zc - 1e-6, xtol=1e-12)
check("Proposition 5: the threshold is inside the no-AI worker set and above 0.425", BASIC < zbar < zc, f"{zbar:.6f} ({M.region(H, zbar)[0]}; our number, not printed in the paper)")

ok1 = all(r["match"] for r in results.values())
ok2 = not any("item " in f for f in fails)
head("RESULT")
lines.append(f"Printed values: {sum(r['match'] for r in results.values())} of {len(results)} round to print.")
lines.append(f"Proposition 6, items 1 to 4, both panels: {'all hold' if ok2 else 'NOT all hold'}.")
lines.append(f"Match rule: {'met' if ok1 and ok2 else 'NOT met'}. Checks failed: {len(fails)} of {sum(l.startswith('[') for l in lines)}.")
open(os.path.join(OUT, "checks.txt"), "w").write("\n".join(lines).strip() + "\n")
json.dump({"targets": results, "accounts": acc, "cutoffs": {n: [[s[0], s[1], s[2]] for s in e.segments] for n, e in
          [("no AI h=0.5", pre), ("no AI h=0.8125", preb), ("autonomous 0.425", A), ("autonomous 0.85", D),
           ("non-autonomous 0.425", non[BASIC]), ("non-autonomous 0.85", non[ADV])]},
          "non-autonomous wage at 1": {str(x): non[x].w(1) for x in non}, "proposition 5 threshold": zbar, "failed": fails},
          open(os.path.join(OUT, "results.json"), "w"), indent=1, default=bool)
print("\n".join(lines))


def panel(ax, curves, ticks, cuts, title):
    ax.plot(Z, Z, ":", color="0.4", lw=1)
    for w, st in curves:
        ax.plot(Z, w, **st)
    for c in cuts:
        ax.axvline(c, ls=":", color="0.75", lw=.8)
    for y, lab in ticks:
        ax.plot(0, y, "k_", ms=8); ax.annotate(lab, (0, y), xytext=(-6, 0), textcoords="offset points", ha="right", va="center", fontsize=9)
    ax.set_yticks([]); ax.set_xlim(0, 1); ax.set_ylim(0, 2.08); ax.set_xticks([0, 1]); ax.set_xlabel("knowledge z"); ax.set_title(title, fontsize=10)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


thick, grey, dash = dict(color="k", lw=2.4), dict(color="0.55", lw=1.4), dict(color="k", lw=2.4, ls=(0, (2.5, 1.2)))
cuts = lambda eq: [s[2] for s in eq.segments[:-1]]
def fig(name, a, b, note=""):
    f, ax = plt.subplots(1, 2, figsize=(10, 5)); f.suptitle(note, fontsize=9, y=0.02, va="bottom"); panel(ax[0], *a); panel(ax[1], *b); f.tight_layout(rect=(0, .04 if note else 0, 1, 1)); f.savefig(os.path.join(OUT, name), dpi=130); plt.close(f)
v = lambda y, k=2: (y, f"{y:.{k}f}")
fig("figure3.png", ([(W["pre"], thick)], [v(pre.w(1)), v(pre.w(0))], cuts(pre), "(a) No AI, h = 1/2"), ([(W["preb"], thick)], [v(preb.w(1)), v(preb.w(0))], cuts(preb), "(b) No AI, h = 0.8125"))
fig("figure4.png", ([(W["a", BASIC], thick)], [v(A.w(1), 0), v(A.w(0), 3), (BASIC, "AI")], cuts(A), "(a) Autonomous AI, 0.425"), ([(W["a", ADV], thick)], [v(D.w(1), 0), v(D.w(0), 3), (ADV, "AI")], cuts(D), "(b) Autonomous AI, 0.85"))
fig("figure5.png", ([(W["pre"], grey), (W["a", BASIC], thick)], [v(A.w(1), 0), v(pre.w(1))], cuts(A), "(a) AI 0.425: autonomous (black), none (grey)"), ([(W["pre"], grey), (W["a", ADV], thick)], [v(D.w(1), 0), v(pre.w(1))], cuts(D), "(b) AI 0.85: autonomous (black), none (grey)"))
fig("figure9.png", ([(W["pre"], grey), (W["a", BASIC], thick), (W["n", BASIC], dash)], [(BASIC, "AI")], [zc, BASIC], "(a) AI knowledge 0.425"), ([(W["pre"], grey), (W["a", ADV], thick), (W["n", ADV], dash)], [(ADV, "AI")], [zc, ADV], "(b) AI knowledge 0.85"), "wage with autonomous AI (solid), with non-autonomous AI (dashed), without AI (grey); dotted: wage equal to knowledge")
