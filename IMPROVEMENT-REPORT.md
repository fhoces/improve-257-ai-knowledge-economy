# Improvement report: Artificial Intelligence in the Knowledge Economy

| | |
|---|---|
| Study | Artificial Intelligence in the Knowledge Economy |
| Authors | Enrique Ide and Eduard Talamas, 2025 |
| Version used | arXiv 2312.05481, version 12, https://arxiv.org/abs/2312.05481v12, with the authors' Online Appendix of 23 February 2025 |
| Census score before | 4 of 7: result figures published as drawing formulas; the code that computes them not published |
| Census score after | 6 of 7: our code solves the paper's model on its printed parameters and gives every printed value compared. Marks: "our code", "parameters as printed", "solution method and compute chosen by us" |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6 (code, checks, report; a second agent on the same model repeated the checks and corrected the work); the plan by Claude Fable 5.2, under the census project's improvement protocol |
| Cost | 6.69 dollars at API list prices: 2.15 for the searches and their check, 2.65 for the code and its checks and 1.89 for the second check, all of 22 December |

## 1. Summary
The paper compares wages and output without AI, with autonomous AI and with AI that can only advise, and draws them for one
example economy. The authors posted the drawing formulas but not the computation behind them. This work adds code that solves
the example from the printed equations: every printed axis value comes out, and the paper's main comparisons hold in both cases.

## 2. What the authors published
- The paper, on arXiv and in the Journal of Political Economy 133(12), December 2025.
- The LaTeX source on arXiv. It draws the wage curves of Figures 3, 4, 5, 7 and 9 from formulas, many with numbers typed in.
- An Online Appendix of 75 pages, linked from both authors' web pages. It prints the equations of every equilibrium used here.

No code for this paper was found. Places searched on 22 December 2026: both authors' web pages, arXiv versions 6, 10, 11 and
12, the typeset article, DataCite, Zenodo, OSF, Hugging Face and GitHub. The authors published MATLAB code for another paper of
theirs, "The Impact of AI on Global Knowledge Work" (Mendeley Data, doi 10.17632/h7bz4b457p). Its description names only
the figures of that paper. It was not opened or used. Versions 6 and 10 hold charts made in MATLAB, so the
authors have code for those firm-size charts. They are not the main output. GitHub has student repositories on the paper by other
people, which were not opened. Not looked at: the journal's own page (it refuses scripts), Harvard Dataverse (server
errors, then access denied) and ICPSR.

## 3. What was improved
- `code/model.py` solves the three economies: no AI (Proposition 1), autonomous AI (Proposition 2) and non-autonomous AI
  (Lemma 2.8 of the appendix). It finds who works, who solves problems, who is matched with whom, and every wage.
- `code/run_all.py` writes the wage tables, draws Figures 3, 4, 5 and 9 again, and runs the checks.
- `code/lp_check.py` solves the same economies by a second method that shares no code with the first.
- `code/second_check.py` tests the cases of the equilibrium that the figures never use, and other helping costs.
- `MODEL.md` lists each equation with its page.

## 4. How it was checked
The implementing agent ran every check. A second agent ran them again from a clean copy and got the same tables, figures and
check files. It also read the equations of the paper and of the Online Appendix beside the code, line by line. The match rule was
written before the first run by the census project, in its improvement plan (MATCH-RULE.md). That plan had already worked out five of the printed
values by hand, so those five were not a surprise. The rule: each printed value rounds to its printed digits, and items 1 to
4 of Proposition 6 hold in both panels of Figure 9.

| Printed in the paper | Printed | This work | Result |
|---|---|---|---|
| Figure 3(a), no AI: wage of the most knowledgeable | 1.58 | 1.5777 | matches |
| Figure 3(a), no AI: wage of the least knowledgeable | 0.36 | 0.3570 | matches |
| Figure 3(b), higher helping cost: most knowledgeable | 1.23 | 1.2308 | matches |
| Figure 3(b), higher helping cost: least knowledgeable | 0.13 | 0.1262 | matches |
| Notes of Figure 3: threshold of the helping cost | 3/4 | 3/4 exactly | matches |
| Figure 4(a), autonomous AI, knowledge 0.425: most knowledgeable | 2 | 2.0000 | matches |
| Figure 4(a): least knowledgeable | 0.267 | 0.2666 | matches |
| Figure 4(b), autonomous AI, knowledge 0.85: most knowledgeable | 2 | 2.0000 | matches |
| Figure 4(b): least knowledgeable | 0.425 | 0.4250 | matches |
| Figure 9, non-autonomous AI: least knowledgeable | the AI's knowledge | 0.425 and 0.85 | matches |

The paper's main claim (Proposition 6), in the two cases of Figure 9:

| Claim | AI knowledge 0.425 | AI knowledge 0.85 |
|---|---|---|
| 1. Output is higher with autonomous than with non-autonomous AI (compute = 3, our choice) | holds: 2.035 against 0.696 | holds: 3.263 against 0.871 |
| 2. Non-autonomous AI creates losers | holds: above knowledge 0.77 | holds: above knowledge 0.80 |
| 3. The least knowledgeable gain most from non-autonomous AI (wage at 0: non-autonomous, no AI, autonomous) | holds: 0.425, 0.357, 0.267 | holds: 0.850, 0.357, 0.425 |
| 4. The most knowledgeable earn more with autonomous AI (wage at 1: autonomous, non-autonomous) | holds: 2.000, 1.556 | holds: 2.000, 1.239 |

- **The solutions are equilibria.** At the computed wages no possible firm can make a profit, and everyone has one job.
- **Second method.** A linear program that only maximizes output gives the same output (within 0.02 percent), the same price
  of compute, and wages with a median gap under 0.001 and a largest gap of 0.008 (200 knowledge levels instead of a continuum).
- **The appendix's closed forms** for the first two economies agree to 14 digits, after the correction in section 6.
- **The authors' drawn curves.** After the first run, our curves were compared with the formulas in the authors' LaTeX source.
  All 49 drawn curves lie within 0.005 of ours. The largest gap, 0.0046, is at the right end of Figure 9(b), where the authors'
  typed numbers are rounded. None of those numbers is in our code. A few of them, for autonomous AI, were
  quoted in the notes the implementing agent read before it wrote the code. Those for non-autonomous AI were not.
- **Cases outside the figures.** The equilibrium has six possible forms, and the figures with AI use three. All six were
  solved, for six helping costs below 3/4 and 24 levels of AI knowledge. In none can a firm make a profit. This found one error:
  for helping costs just below 3/4 the code stopped without an answer in 22 cases of non-autonomous AI. It is corrected, and
  no table or figure changed.
- **One test failed on the first run.** The census project's plan read "maximizes labor income" in Proposition 6 as "labor income is highest
  with non-autonomous AI". It is not: at AI knowledge 0.425 it is 0.696, against 0.760 with autonomous AI. The appendix (Lemma 2.7) says
  something else: the equilibrium is the best allocation among those possible with that kind of AI. That was then tested by the
  second method and holds. The first test became a printed note. No result changed.

**How strong is this match?** The paper proves these claims, so correct code has to return them. The match shows that the printed
equations and parameters are enough to get back to the figures. It says nothing about how well the model describes the economy.

## 5. What it does not do
- It is one example with uniform knowledge. It does not test the claims for other distributions.
- It uses no data and estimates nothing about the US economy.
- It does not redraw Figure 6 or Figure 7. The statements they illustrate were tested, and the curves of Figure 7 were compared.
- It does not check the proofs, or the extensions in the appendix.
- The authors have not confirmed it.

## 6. Choices the paper does not state
All are in `out/choices.tsv`.

- **Match rule** (fixed before the first run). The main output is a sentence, so the rule above was needed.
- **Amount of compute** (our choice). The paper gives a lower bound and no value. The value 3 is above the bound in both cases.
  Wages do not depend on it. Output with autonomous AI grows with it, so the size of the output gap means little. Its sign
  does not depend on it: at the smallest amount the equilibrium can use, output is still higher with autonomous AI, by 0.51 in
  both cases.
- **A formula where the paper and its appendix disagree** (our choice). For workers helped by autonomous AI, the paper's
  Proposition 2 and the appendix's Lemma 4.1 print different wages. The paper's version follows from its zero-profit condition and
  gives the printed 0.425. The appendix's gives 0.489. The paper's is used, and the other looks like a misprint. Two more
  lines of Lemma 4.1 look misprinted. `MODEL.md` lists them.
- **Solution method.** Root searches and numerical integration. The paper names none.

## 7. How to get the data
None. The model uses no data. The paper (https://arxiv.org/abs/2312.05481v12) and its LaTeX source (https://arxiv.org/src/2312.05481v12)
are free on arXiv, and the Online Appendix is linked from https://www.enriqueide.com and https://www.eduardtalamas.com. Nothing of the
authors is in this repository.

## 8. How to run it
From the folder `improved/`, with Python 3.11 and the versions in `requirements.txt`, run `python3 code/run_all.py`, then `python3 code/lp_check.py` and
`python3 code/second_check.py`. Each takes seconds. `python3 code/compare_source.py <file>` needs the LaTeX file, which you download from arXiv (section 7).

## 9. Files
- `code/`: the programs.
- `output/`: tables, figures and check results.
- `out/choices.tsv`: the choices.
- `MODEL.md`, `TARGETS.md`, `MATCH-RULE.md`: equations, printed values and the rule.
- `README.md`, `requirements.txt`: the commands and the package versions.
