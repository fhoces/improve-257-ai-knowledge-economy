# Improvement of "Artificial Intelligence in the Knowledge Economy" (Ide and Talamas, arXiv 2312.05481, version 12)

Code written from the paper and its Online Appendix. It solves the example economy of the figures without AI, with
autonomous AI and with non-autonomous AI. The authors published no code for this. The model uses no data. The report is
[../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## Commands

    pip install -r requirements.txt
    python3 code/run_all.py        # tables, figures and output/checks.txt (seconds)
    python3 code/lp_check.py       # second method, after run_all.py
    python3 code/second_check.py   # cases the figures do not use, and item 1 for any amount of compute
    python3 code/h0_exact.py       # exact value of h0
    python3 code/compare_source.py <Ide-Talamas.tex>   # comparison with the authors' drawn curves (prints the size of the gaps only)

The last command needs the LaTeX source of arXiv 2312.05481v12, which you download yourself from arXiv. It is the
authors' work and is not included.
Python 3.11 was used.

## Files

- MODEL.md: every equation with its page, and three lines where the appendix and the paper disagree.
- TARGETS.md and MATCH-RULE.md: what is compared and the rule, both written before the first run.
- code/model.py: the equilibria. code/closed_forms.py: the appendix's closed forms, a cross-check only.
- out/choices.tsv: every choice.
- output/: tables, figures, results.json, checks.txt, lp_check.txt, second_check.txt, h0_exact.txt, compare_source.txt, figures-compare.md.

## Choices

- Compute. The paper prints no amount. mu = 3 was fixed before the first run. It is above the paper's bound (2.17 and
  2.24). Wages do not depend on it. Output does, and output/checks.txt shows the output gap for mu from the bound to 10.
  output/second_check.txt shows that the gap is positive for every amount the equilibrium allows.
- Wage of workers helped by autonomous AI. The paper's formula is used, not the one in the appendix (MODEL.md).
- Root searches are bracketed. Each has one sign change on its bracket, and three other starts give the same root.
- The tables have 1,001 knowledge levels.

## Reading of Proposition 6

The proposition says that the equilibrium with non-autonomous AI "maximizes labor income". The census project's improvement plan read this
as "labor income is highest with non-autonomous AI". The first run tested that and it failed: at AI knowledge 0.425 labor
income is 0.6958 with non-autonomous AI and 0.7602 with autonomous AI. The appendix (Lemma 2.7, page 21) gives the
meaning: among the allocations possible with non-autonomous AI, the equilibrium has the most output, and all of it is labor
income. lp_check.py tests that and it holds. The first test was replaced by a printed note. No equation, parameter or table changed.
