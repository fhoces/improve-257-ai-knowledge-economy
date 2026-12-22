# Improvement of "Artificial Intelligence in the Knowledge Economy" (Ide and Talamas)

arXiv 2312.05481, version 12, with the authors' Online Appendix of 23 February 2025. Published in the Journal of Political Economy 133(12), December 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
and its Online Appendix, that solves the paper's example economy without AI, with autonomous AI and with non-autonomous AI, and checks every value
printed in the figures and the comparisons of Proposition 6. The authors published no code. The model uses no data. Everything is in `improved/`.
It holds none of the authors' materials.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2312.05481v12 (version 12). The typeset version is in the Journal of Political Economy.
- **The Online Appendix** (23 February 2025): linked from the authors' web pages, https://www.enriqueide.com and https://www.eduardtalamas.com.
- **The authors' code and data**: none was found for this paper. Section 2 of the report lists the places searched.
- **The LaTeX source of the paper** (only for the optional comparison with the authors' drawn curves): https://arxiv.org/src/2312.05481v12.
  Download it and unpack it yourself. It is not included here.
- **Inputs**: none. The model uses no data.

## Running

Python 3.11 with numpy, scipy, matplotlib and sympy (versions in `improved/requirements.txt`). From `improved/`:

    pip install -r requirements.txt
    python3 code/run_all.py        # tables, figures and output/checks.txt, seconds
    python3 code/lp_check.py       # second method, after run_all.py
    python3 code/second_check.py   # cases the figures do not use
    python3 code/h0_exact.py       # exact value of h0

The optional comparison, `python3 code/compare_source.py <Ide-Talamas.tex>`, needs the LaTeX source above.
