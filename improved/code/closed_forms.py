"""Closed forms printed in the authors' Online Appendix for uniform knowledge, h below 3/4 unless stated.
Cross-check only; model.py does not use them. Lemma 3.1 (page 28) and Lemma 4.1 (pages 30 and 31)."""
from math import sqrt


def pre_ai(z, h):
    if h > 0.75:
        q = sqrt(h * h - 4 * h + 3)
        zl, zb = 1 - 1 / h + q / h, 2 / h - 1 - q / h
        if z <= zl:
            return z + h * (zl - z) ** 2 / 2
        if z <= zb:
            return z
        return 1 + zb - sqrt((1 + zb) ** 2 - 2 * (z + zb) / h + 1 / h ** 2)
    zc = (1 + h - sqrt(1 + h * h)) / h
    if z <= zc:
        return zc - h * zc * (2 + h * zc) / (2 * (1 + h * (1 - zc))) * (1 - z) + h * z * z / 2
    return (h + 2 * zc) / (1 + h * (1 - zc)) - sqrt(max(0.0, 1 - 2 * (z - zc) / h))


def autonomous_r1(z, h, x):
    z1 = x * (2 - h * x) / (2 * (1 - h * (1 - x)))
    top = z1 + h * x - h * x * x / 2
    if z <= x:
        return z1 - h * z1 * (1 - z) + h * z * z / 2
    if z <= z1:
        return z
    if z <= top:
        return 1 + z1 - sqrt(1 - 2 * (z - z1) / h)
    return (z - x) / (h * (1 - x))


def autonomous_r2(z, h, x, wa="paper"):
    """wa="paper" uses Proposition 2 for workers helped by AI; wa="appendix" the line printed in Lemma 4.1.
    The top of Sp uses constraint (1); the matching line printed in Lemma 4.1 gives m(zAI) = zAI (see MODEL.md)."""
    z2 = x - sqrt(2 * x * (1 - x))
    top = x + h * (x - z2) - h * (x * x - z2 * z2) / 2
    if z <= z2:
        return x * (1 - h * (1 - z)) if wa == "paper" else x * (1 - x * h * (1 - z))
    if z <= x:
        return x - h * z2 * (1 - z2 / 2) - h * (x - z2) * (1 - z) + h * z * z / 2
    if z <= top:
        return 1 + x - z2 - sqrt((1 - z2) ** 2 - 2 * (z - x) / h)
    return (z - x) / (h * (1 - x))
