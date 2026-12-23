# Improvement of "Some Simple Economics of AGI" (Catalini, Hui and Wu)

arXiv 2602.20946, version 2, 25 February 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that computes its model of the cost to automate and the cost to verify, draws its three figures, and shows its first
proposition at work on simulated tasks. The paper does not print most settings of the figures. They were read off the figures or chosen by the
census project. Everything is in `improved/`. It holds none of the authors' materials.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2602.20946. The authors published no code for it. Section 2 of the report lists the places searched.
- **The three figures as images**: PNG files in the paper's source archive, https://arxiv.org/e-print/2602.20946. They are needed only to read
  the settings off the figures again; the readings are in `improved/out/`.
- **Data**: none. The model uses no data.

## Running

Python 3 with numpy, scipy, matplotlib and pillow. From `improved/`:

    pip install -r requirements.txt
    python3 code/settings.py        # settings from the readings
    python3 code/run_figures.py     # the three figures and Proposition 1
    python3 code/checks.py          # ends with one FAIL (Figure 1), explained in section 4 of the report
    python3 code/second_check.py    # the second check
