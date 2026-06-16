# The Checking Ratio: Verification Costs and the Entry-Level Hypothesis of AI

Working materials for the paper *The Checking Ratio: Verification Costs and the
Entry-Level Hypothesis of AI* (Ram Ganeshan, Raymond A. Mason School of Business,
William & Mary).

**Thesis.** AI substitutes for labor when its output is cheap to *verify*, not merely
cheap to generate. The paper introduces the **checking ratio** ρ = s/t (time to verify
one AI output ÷ time to do the task), derives the adoption rule

> AI-with-verification beats human work iff  r > (w_v/w)·ρ + c/(wt),

and three implications — a wage-neutrality knife-edge, a structural cap on savings
that can turn negative, and a *conditional* entry-level ladder — shows that agentic
AI operates inside the same logic, calibrates the average checking ratio from the
GDPval benchmark (≈ 0.25), and documents U.S. labor-market facts consistent with the
mechanism. It is a theory-and-calibration paper; it does not estimate AI's causal
effect on employment.

## Contents
- `paper/checking_ratio.tex` — the paper (LaTeX). `paper/checking_ratio.pdf` — compiled.
- `paper/references.bib` — bibliography.
- `paper/*.png` — figures: break-even frontier, aggregate-adoption curve, Facts 1–3.
- `The_Checking_Cost_policy_brief.docx` — a widely readable policy brief. `build_doc.js` regenerates it (`node build_doc.js`, with `docx` installed).
- Scripts — `fact3_build.py` (Fact 3 CPS figure), `analysis.py`, `calibrate.py`,
  `make_figure.py`, `complete_cps_ind.py`, `pilot_p1.py`, `pilot_multirater.py`.
- `sources.md` — data provenance for every number in the paper.

## Building
- **Paper:** in `paper/`, run `pdflatex checking_ratio && bibtex checking_ratio && pdflatex checking_ratio && pdflatex checking_ratio`.
- **Fact 3 figure:** `python3 fact3_build.py` (needs `pandas`, `matplotlib`, `openpyxl`). The required inputs — `data/cps/monthly/`, `data/exposure_index.csv`, `data/census_soc_xwalk.xlsx` — are included.

## Data
The large raw inputs (≈ 1.2 GB of CPS basic-monthly microdata, BLS bulk files,
O*NET extracts) and third-party paper PDFs are **not** included in this repository.
All are public and re-downloadable; provenance is documented in `sources.md`. The
small derived inputs needed to rebuild the Fact 3 figure are included under `data/`.
