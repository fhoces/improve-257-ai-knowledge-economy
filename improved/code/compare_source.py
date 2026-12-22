"""Comparison only, written and run after the first complete run. Usage: python3 code/compare_source.py <Ide-Talamas.tex>
Reads the plotted formulas of Figures 3, 4, 5, 7 and 9 from the authors' LaTeX source (arXiv 2312.05481v12), which the
reader downloads, at run time and measures their distance from our curves. The formulas are not stored here, model.py
never sees them, and only the size of each gap is printed."""
import os
import re
import sys
from math import sqrt

import numpy as np

import model as M

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")
tex = open(sys.argv[1], errors="replace").read()
OK = re.compile(r"^(?:x|sqrt|[0-9.+\-*/() ]|\*\*)+$")


def expr(s):
    s = s.replace("\\x", "x").replace("^", "**").replace("{", "(").replace("}", ")").strip()
    s = re.sub(r"\s+", " ", s)
    assert OK.match(s), s                     # only arithmetic is evaluated
    return eval("lambda x: " + s, {"__builtins__": {}, "sqrt": sqrt})


pre, preb = M.pre_ai(.5), M.pre_ai(.8125)
A = {k: M.autonomous(.5, x) for k, x in (("a", .425), ("b", .85))}
B = {k: M.non_autonomous(.5, x) for k, x in (("a", .425), ("b", .85))}
blocks = re.findall(r"\\begin\{figure\}.*?\\end\{figure\}", tex, re.S)
worst, count, undefined = {}, {}, 0
for fig, key in (("3", "Illustration of the Pre-AI Equilibrium"), ("4", "Illustration of the Post-AI Equilibrium"), ("5", "Comparison of the Pre-"),
                 ("7", "Decomposing the Effects"), ("9", "Non-Autonomous AI vs. Autonomous")):
    b = [t for t in blocks if key in t][0]
    for st, dom, xs, ys in re.findall(r"\\draw\[([^\]]*?)domain=([^,\]]*)[^\]]*\]\s*plot\s*\(([^,]*),(.*?)\)\s*;", b, re.S):
        if "thick" not in st:
            continue
        lo, hi = (expr(t)(0) for t in dom.split(":"))
        fx, fy = expr(xs), expr(ys)
        # a panel drawn to the right is shifted either in the first coordinate or in the domain
        shift = fx(0) if fx(0) else (1.25 if fig == "3" and lo >= 1.25 else 0.0)
        in_dom = shift if not fx(0) else 0.0
        panel = "a" if shift == 0 or fig == "7" else "b"
        kind = "none" if fig == "3" or "gray" in st else ("non-autonomous" if "dashed" in st else "autonomous")
        eq = {"none": preb if (fig, panel) == ("3", "b") else pre, "autonomous": A[panel], "non-autonomous": B[panel]}[kind]
        g = []
        for t in np.linspace(lo, hi, 300):
            z = min(max(t - in_dom, 0), 1)
            try:
                g.append((abs(fy(t) - eq.w(z)), z))
            except (ValueError, ZeroDivisionError):
                g.append((float("nan"), z))
        bad = sum(v != v for v, _ in g)
        m, z = max((q for q in g if q[0] == q[0]))
        worst[fig] = max(worst.get(fig, 0), m)
        # only the size of the gap is kept, not where the authors' curves start, end or bend
        count[fig] = count.get(fig, 0) + 1
        undefined += bad
L = [f"Figure {k}: {count[k]} curves compared, largest gap {worst[k]:.5f}" for k in worst]
L.append(f"Curves compared: {sum(count.values())}; points where a drawn formula was not defined: {undefined}.")
open(os.path.join(OUT, "compare_source.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
