"""Equilibria of Ide and Talamas, "Artificial Intelligence in the Knowledge Economy" (arXiv 2312.05481, version 12),
for knowledge uniform on [0,1]. Equations and pages: ../MODEL.md. Parameters come from the caller; no curve number of
the authors is stored here. Each solver returns an Equilibrium with cutoffs, a wage function and a match function."""
from dataclasses import dataclass
from math import sqrt
from scipy.integrate import quad
from scipy.optimize import brentq

EPS = 1e-13


def n(z, h):
    """Team size, page 11."""
    return 1.0 / (h * (1.0 - z))


def H(z, h):
    """Solver time needed by workers in [0, z]; the integral of h(1-u)."""
    return h * (z - z * z / 2.0)


def H_inv(t, h):
    return 1.0 - sqrt(max(0.0, 1.0 - 2.0 * t / h))


@dataclass
class Pair:
    """Human workers [a, b] matched in order with human solvers [s0, s1], constraint (1). C is the wage of solver s0."""
    a: float
    b: float
    s0: float
    h: float
    C: float = float("nan")

    @property
    def s1(self):
        return self.m(self.b)

    def m(self, z):
        return self.s0 + H(z, self.h) - H(self.a, self.h)

    def e(self, s):
        return min(max(H_inv(s - self.s0 + H(self.a, self.h), self.h), self.a), self.b)

    def I(self, s):
        """Integral of n(e(u)) from s0 to s."""
        if s <= self.s0:
            return 0.0
        return quad(lambda u: n(min(self.e(u), 1 - EPS), self.h), self.s0, s, epsabs=1e-12, epsrel=1e-12, limit=200)[0]

    def w_solver(self, s):
        return self.C + self.I(s)

    def w_worker(self, z):
        s = self.m(z)
        return s - self.w_solver(s) * self.h * (1.0 - z)


@dataclass
class Equilibrium:
    case: str
    h: float
    zai: float        # None without AI
    r: float
    segments: list    # (label, low, high, wage function), in order of knowledge
    pair: Pair

    def find(self, z):
        for s in self.segments:
            if z <= s[2] + EPS and s[2] > s[1]:
                return s
        return self.segments[-1]

    def w(self, z):
        return self.find(z)[3](z)

    def occ(self, z):
        return self.find(z)[0]

    def match(self, z):
        o = self.occ(z)
        if o == "Wp":
            return self.pair.m(z)
        if o == "Sp":
            return self.pair.e(z)
        return self.zai if o in ("Wa", "Sa") else float("nan")

    def cut(self, label):
        for s in self.segments:
            if s[0] == label:
                return s[1], s[2]
        return None


def continuity_C(p, h):
    """C that makes the wage continuous where the top worker b meets the bottom solver b (no independent producers)."""
    L = p.I(p.s1)
    k = h * (1.0 - p.b)              # 1/n(b)
    return (p.s1 - k * L) / (1.0 + k)


def pre_ai_no_I(h):
    zc = brentq(lambda x: H(x, h) - (1 - x), 0, 1, xtol=1e-15)
    p = Pair(0.0, zc, zc, h)
    p.C = continuity_C(p, h)
    return p


def h0():
    """The h at which the wage of the lowest solver equals her knowledge (Proposition 1, last bullet)."""
    return brentq(lambda h: pre_ai_no_I(h).C - pre_ai_no_I(h).s0, 0.05, 0.999, xtol=1e-13)


def pre_ai(h):
    p = pre_ai_no_I(h)
    if p.C > p.s0:
        seg = [("Wp", 0.0, p.b, p.w_worker), ("Sp", p.s0, 1.0, p.w_solver)]
        return Equilibrium("no AI", h, None, 0.0, seg, p)

    def make(zl):
        zb = 1 - H(zl, h)
        return Pair(0.0, zl, zb, h, zb)
    zl = brentq(lambda x: make(x).w_worker(x) - x, 1e-6, p.b, xtol=1e-15)
    p = make(zl)
    seg = [("Wp", 0.0, zl, p.w_worker), ("I", zl, p.s0, lambda z: z), ("Sp", p.s0, 1.0, p.w_solver)]
    return Equilibrium("no AI, independent producers", h, None, 0.0, seg, p)


def region(h, x):
    """R1, R2 or R3 of appendix page 30, from the definitions of Gamma_w and Gamma_s."""
    zc = pre_ai_no_I(h).b
    if x <= zc:
        p = Pair(0.0, x, x, h)
        g = n(x, h) * (p.s1 - x) - x - p.I(p.s1)
        return ("R1" if g < 0 else "R2"), g
    a = H_inv(H(x, h) - (1 - x), h)   # e_s(x; x): workers [a, x] fill solvers [x, 1]
    p = Pair(a, x, x, h)
    g = 1 / h - x - p.I(1.0)
    return ("R3" if g < 0 else "R2"), g


def r1_gap(z1, h, x):
    return Pair(0.0, x, z1, h, z1).w_worker(x) - x


def r2_gap(z2, h, x):
    return Pair(z2, x, x, h, x).w_worker(x) - x


def autonomous(h, x):
    reg, _ = region(h, x)
    w_a = lambda z: x * (1 - h * (1 - z))         # Proposition 2: zAI (1 - 1/n(z))
    s_a = lambda z: n(x, h) * (z - x)
    ident = lambda z: z
    if reg == "R1":
        z1 = brentq(r1_gap, x, 1 - H(x, h), args=(h, x), xtol=1e-15)
        p = Pair(0.0, x, z1, h, z1)
        seg = [("Wp", 0.0, x, p.w_worker), ("I", x, z1, ident), ("Sp", z1, p.s1, p.w_solver), ("Sa", p.s1, 1.0, s_a)]
    elif reg == "R2":
        lo = H_inv(max(0.0, H(x, h) - (1 - x)), h)   # below this the solvers would run past knowledge 1
        z2 = brentq(r2_gap, lo, x - 1e-9, args=(h, x), xtol=1e-15)
        p = Pair(z2, x, x, h, x)
        seg = [("Wa", 0.0, z2, w_a), ("Wp", z2, x, p.w_worker), ("Sp", x, p.s1, p.w_solver), ("Sa", p.s1, 1.0, s_a)]
    else:
        def make(zl):
            return Pair(zl, H_inv(H(zl, h) + 1 - x, h), x, h, x)
        top = H_inv(H(x, h) - (1 - x), h)
        f = lambda zl: make(zl).w_worker(make(zl).b) - make(zl).b
        zl = brentq(f, 0.0, top, xtol=1e-15)
        p = make(zl)
        seg = [("Wa", 0.0, zl, w_a), ("Wp", zl, p.b, p.w_worker), ("I", p.b, x, ident), ("Sp", x, 1.0, p.w_solver)]
    return Equilibrium("autonomous AI, " + reg, h, x, x, seg, p)


def type1a_pair(zl, h):
    """Workers [zl, zb] matched with all solvers [zb, 1]: m(zl) = zb."""
    zb = brentq(lambda b: H(b, h) - H(zl, h) - (1 - b), zl, 1.0, xtol=1e-15)
    p = Pair(zl, zb, zb, h)
    p.C = zb + (1 / h - zb - p.I(1.0)) / (1 + n(min(zb, 1 - EPS), h))
    return p


def type1a_gap(zl, h, x):
    """First condition of Type 1a, Lemma 2.8, divided by n(zl)."""
    p = type1a_pair(zl, h)
    return (p.s0 - x) - p.C * h * (1 - zl)


def type1a_slack(zl, h):
    """1/h - zb - integral of n(e) over the solvers. Positive in Type 1a, zero or negative where Type 2a applies."""
    p = type1a_pair(zl, h)
    return 1 / h - p.s0 - p.I(1.0)


def type2a_pair(zl, h):
    """1/h = zb + integral, m(zl) = zb."""
    def make(zh):
        zb = 1 - (H(zh, h) - H(zl, h))
        return Pair(zl, zh, zb, h, zb)
    top = type1a_pair(zl, h).b
    f = lambda zh: 1 / h - make(zh).s0 - make(zh).I(1.0)
    if f(top) >= 0:                  # edge between the two types: no independent producers
        return make(top)
    return make(brentq(f, zl + 1e-9, top, xtol=1e-15))


def type2a_gap(zl, h, x):
    p = type2a_pair(zl, h)
    return (p.s0 - x) - p.s0 * h * (1 - zl)


def non_autonomous(h, x):
    base = pre_ai(h)
    if x <= base.w(0.0):
        return Equilibrium("non-autonomous AI, not used", h, x, 0.0, base.segments, base.pair)
    flat = lambda z: x
    zl = brentq(type1a_gap, 0.0, x, args=(h, x), xtol=1e-15)
    p = type1a_pair(zl, h)
    if 1 / h > p.s0 + p.I(1.0):
        seg = [("Wa", 0.0, zl, flat), ("Wp", zl, p.b, p.w_worker), ("Sp", p.s0, 1.0, p.w_solver)]
        return Equilibrium("non-autonomous AI, Type 1a", h, x, 0.0, seg, p)
    # Type 2a has a solution only at cutoffs where the slack is not positive; the Type 1a root is one of them
    lo = 0.0 if type1a_slack(0.0, h) <= 0 else brentq(type1a_slack, 0.0, zl, args=(h,), xtol=1e-15)
    hi = x if type1a_slack(x, h) <= 0 else brentq(type1a_slack, zl, x, args=(h,), xtol=1e-15)
    zl = brentq(type2a_gap, lo, hi, args=(h, x), xtol=1e-15)
    p = type2a_pair(zl, h)
    seg = [("Wa", 0.0, zl, flat), ("Wp", zl, p.b, p.w_worker), ("I", p.b, p.s0, lambda z: z), ("Sp", p.s0, 1.0, p.w_solver)]
    return Equilibrium("non-autonomous AI, Type 2a", h, x, 0.0, seg, p)


def _int(f, a, b):
    return quad(f, a, b, epsabs=1e-11, epsrel=1e-11, limit=200)[0] if b > a else 0.0


def labor_income(eq):
    return sum(_int(s[3], s[1], s[2]) for s in eq.segments)


def compute_bound(h, x):
    """Footnote 14, page 14."""
    return H(x, h) + n(x, h) * (1 - x)


def output(eq, mu=0.0):
    """Total output, page 14, and compute left for independent production (idle when AI is non-autonomous)."""
    h, x, y, used = eq.h, eq.zai, 0.0, 0.0
    for lab, a, b, _ in eq.segments:
        if lab == "I":
            y += (b * b - a * a) / 2
        elif lab == "Wp":
            y += _int(eq.pair.m, a, b)
        elif lab == "Wa":
            y += x * (b - a)
            used += H(b, h) - H(a, h)
        elif lab == "Sa":
            y += n(x, h) * (b * b - a * a) / 2
            used += n(x, h) * (b - a)
    left = mu - used
    if x is not None and eq.r > 0:
        y += x * left
    return y, left
