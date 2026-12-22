# Match rule, written before the first run (22 December 2026)

The study's main output is a sentence (Proposition 6), so no percent band on a main number applies. The census project
wrote this rule in its improvement plan, before the first run, and the code was run against it unchanged.

The study counts as matched when both parts hold:

1. **Printed values.** Every value printed on an axis or in the notes of Figures 3, 4, 5 and 7 (TARGETS.md) comes out of
   our code and rounds to the printed digits.
2. **Comparisons.** Items 1 to 4 of Proposition 6 hold with the printed sign, strict where the proposition says strict,
   in both panels of Figure 9 (AI knowledge 0.425 and 0.85).

A value that misses is reported as a miss. No parameter, equation or tolerance is changed because of a result.

The formulas drawn in the authors' LaTeX source are used for nothing in the code. After the first complete run they are
compared with our curves, and the comparison is reported apart (output/compare_source.txt). It is not part of the rule.
