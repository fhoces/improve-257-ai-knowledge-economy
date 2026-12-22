# The model, transcribed from the rendered pages

"p." is a page of arXiv version 12 of the paper. "app." is a printed page of the authors' Online Appendix of 23 February 2025.

## Primitives
- Team size: h n(z) (1 - z) = 1, so n(z) = 1/(h(1 - z)) (p. 11).
- Profits (p. 12): one layer, z - w(z) for a human and zAI - r for an AI agent. Two layers:
  tA(z) = n(z)[zAI - w(z)] - r for z <= zAI; bA(s) = n(zAI)[s - r] - w(s) for s >= zAI; nA(s,z) = n(z)[s - w(z)] - w(s) for z <= s.
- Resource constraint (1) (p. 13): the integral over Y of h(1-u)dG(u) equals the integral over m(Y) of dG(u).
- Compute used by AI solvers: integral over Wa of h(1-z)dG. By AI workers: n(zAI) times the mass of Sa (p. 13).
- Output (p. 14): int_I z dG + zAI mu_i + int_Wp m(z) dG + int_Sa n(zAI) z dG + int_Wa zAI dG.
  Labor income is int_0^1 w dG and compute income is mu r. They add up to output.
- Footnote 14 (p. 14), sufficient for abundant compute: int_0^zAI n(z)^-1 dG + n(zAI)(1 - G(zAI)) < mu.
- The example: G(z) = z; h = 1/2 (h = 0.8125 in Figure 3(b)); zAI = 0.425 or 0.85.

## No AI: Proposition 1 (p. 17)
W below I below S; m strictly increasing; I non-empty if and only if h > h0. w(z) = m(z) - w(m(z))/n(z) on W; w(z) = z on I;
w(z) = C + int_{inf S}^z n(e(u))du on S, C > inf S when h < h0 and C = inf S otherwise. w is continuous.

Uniform case, as solved in the code. Let H(z) = h(z - z^2/2), the solver time asked by workers in [0,z].
- h < h0: the cutoff zc solves H(zc) = 1 - zc, m(z) = zc + H(z), and C is set by continuity at zc.
- h > h0: cutoffs zl < zb solve H(zl) = 1 - zb and w(zl) = zl, with C = zb.
- h0: the h at which C = zc.

## Autonomous AI: Proposition 2 (pp. 19 and 20) and app. pp. 30 and 31
r = zAI. Wages: zAI(1 - 1/n(z)) on Wa; m(z) - w(m(z))/n(z) on Wp; z on I; C + int n(e(u))du on Sp with C = inf Sp;
n(zAI)(z - zAI) on Sa. w(sup W) = sup Wp, w(zAI) = zAI, w(inf S) = inf Sp.
Which sets are empty (app. p. 30): with Gw(x) = n(x)(mw(x;x) - x) - x - int_x^{mw(x;x)} n(ew(u;x))du and
Gs(x) = 1/h - x - int_x^1 n(es(u;x))du,
- R1 (zAI in W, Gw < 0): Wp = [0,zAI], I = (zAI,z1), Sp = [z1,m(zAI)], Sa = [m(zAI),1]. Condition for z1: w(zAI) = zAI.
- R2 (zAI in W with Gw >= 0, or in S with Gs >= 0): Wa = [0,z2], Wp = [z2,zAI], Sp = [zAI,m(zAI)], Sa above. Condition for z2: w(zAI) = zAI.
- R3 (zAI in S, Gs < 0): Wa = [0,zl], Wp = [zl,zb], I = (zb,zAI], Sp = [zAI,1]. Conditions: H(zb) - H(zl) = 1 - zAI and w(zb) = zb.
This settles which sets of the equilibrium can be empty. The top of the worker set in R1 is zAI itself because no worker knows more
than AI, no solver knows less (Proposition 2), and anyone between zAI and z1 earns z alone.

## Non-autonomous AI: Lemma 2.8 (app. pp. 22 and 23)
r = 0. If zAI <= w(0) of the pre-AI case, nothing changes. Otherwise:
- Type 1a: Wa = [0,zl], Wp = [zl,zb], Sp = [zb,1]. Conditions: m(zl) = zb and
  n(zl)(zb - zAI) = zb + (1/(1+n(zb)))[1/h - zb - int_zb^1 n(e(z))dz], valid when 1/h > zb + int_zb^1 n(e(z))dz.
- Type 2a: Wa = [0,zl], Wp = [zl,zh], I = [zh,zb], Sp = [zb,1]. Conditions: 1/h = zb + int_zb^1 n(e(z))dz, zb = n(zl)(zb - zAI), m(zl) = zb.
- Matching: int_z^{top of Wp} h(1-u)dG = int_{m(z)}^1 dG.
- Wages: zAI on Wa; m(z) - w(m(z))/n(z) on Wp; z on I; C + int n(e(u))du on Sp, with
  C = zb + (1/(1+n(zb)))(1/h - zb - int_zb^1 n(e(u))du) in Type 1a and C = zb in Type 2a.
So this block uses the authors' printed equilibrium. It is not a derivation of ours.

## Closed forms used only as a cross-check
Lemma 3.1 (app. p. 28) and Lemma 4.1 (app. pp. 30 and 31).

## Where the paper and the appendix disagree
Found while transcribing, before the first run. The code follows the paper's Proposition 2 and profit equations.
1. Wage of workers helped by autonomous AI. The paper (pp. 20 and 21) has zAI(1 - 1/n(z)), and derives it from zero profits
   with r = zAI. Lemma 4.1 prints zAI(1 - zAI/n(z)). At zAI = 0.85 and z = 0 the first gives 0.425, the label of Figure 4(b).
   The second gives 0.489 and breaks zero profits. We read the appendix line as a misprint.
2. Matching in R2. Lemma 4.1 prints m(z;z2) = zAI + h(z - zAI) - h(z^2 - zAI^2)/2. That gives m(zAI) = zAI, not m(z2) = zAI.
   Constraint (1) gives the same line with z2 in place of zAI.
3. R3 upper cutoff. Lemma 4.1 prints zb = 1 + (1-zAI)/(1-h zAI) + (1-h zAI)/(2h), which is above 1. With
   a minus sign before the first fraction, the line and the wages printed below it equal our solution (code/second_check.py).
   R3 is not used for any figure.
