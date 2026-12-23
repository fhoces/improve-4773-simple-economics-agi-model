# Code for the model of "Some Simple Economics of AGI"

Catalini, Hui and Wu (2026), arXiv 2602.20946 version 2. The authors publish no code. This is new Python code written from the paper.
It is not the authors' code. See the report, [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

| File | What it does |
|---|---|
| `code/read_figures.py` | reads curves and markers off the three figure images (run before the model) |
| `code/settings.py` | turns the readings into settings, each from one named place, and writes `out/choices.tsv` |
| `code/model.py` | the core model: equations (19) to (25) of the paper |
| `code/run_figures.py` | the three figures (`out/figures.png`) and Proposition 1 on simulated tasks (`out/proposition1.tsv`) |
| `code/checks.py` | tests of the code, Proposition 1, and the comparison with the authors' figures |
| `code/second_check.py` | the curves solved by hand, all unused readings, other time paths, and a test of the marker reader |

Run from this folder: `pip install -r requirements.txt`, `python3 code/settings.py`, `python3 code/run_figures.py`,
`python3 code/checks.py`, `python3 code/second_check.py`. Seconds in all. `checks.py` ends with one FAIL, explained in section 4 of the report.

No data are needed. The readings are in `out/`, so the images are needed only for
`python3 code/read_figures.py <folder with the images> out`: they are the three PNG files in the source archive of the paper,
https://arxiv.org/e-print/2602.20946.
