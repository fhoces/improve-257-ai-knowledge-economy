"""Exact h0 for uniform knowledge (sympy). C = (1 - k z)/(1 + k), k = h(1 - z), is the wage of the lowest solver; the
integral of n(e(u)) over all solvers is z. h0 is where C = z and the time constraint h(z - z^2/2) = 1 - z both hold."""
import os
import sympy as sp

h, z = sp.symbols("h z", positive=True)
k = h * (1 - z)
sol = sp.solve([sp.numer(sp.together((1 - k * z) / (1 + k) - z)), h * (z - z ** 2 / 2) - (1 - z)], [h, z], dict=True)
sol = [s for s in sol if 0 < s[h] < 1 and 0 < s[z] < 1]
t = f"solutions with h and z inside (0,1): {sol}\n[{'pass' if len(sol) == 1 and sol[0][h] == sp.Rational(3, 4) else 'FAIL'}] h0 is exactly 3/4, as printed in the notes of Figure 3\n"
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "h0_exact.txt"), "w").write(t)
print(t)
