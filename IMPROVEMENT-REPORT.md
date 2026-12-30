# Improvement report: Some Simple Economics of AGI

| | |
|---|---|
| Study | Some Simple Economics of AGI |
| Authors | Christian Catalini, Xiang Hui and Jane Wu, 2026 |
| Version used | arXiv 2602.20946 version 2, 25 February 2026, https://arxiv.org/abs/2602.20946 |
| Census score before | 2 of 6: a theoretical model stated in full, with no number of its own; no code published |
| Census score after | 3 of 6: code now exists for the model and its three figures; marks "our code", "settings read off the authors' figures or chosen by us" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol; the second check was made by another run of the same model |
| Cost | 3.58 dollars at API list prices: 2.03 for the searches, the code and its checks and 1.55 for the second check and this repository |

## 1. Summary
The paper draws three figures from its model with a program it does not publish, and does not state most of their settings. This work adds
Python code for the model, draws the three figures, and shows the first proposition at work on simulated tasks. The score rises because the
code now exists; no match with the paper's main output is claimed, since that output is a statement in words.

The agreement with Figures 2 and 3 is partly built in. Twelve settings that the paper does not print were read from twelve places in those
same two figures. After those, 183 readings along the curves are left. The plan named 91 of them for the comparison, and all 91 agree within
4 percent. The other 92 were compared in the second check, and agree within 2 percent. Figure 1 does not agree: the code gives a verified
share of 0.550 and the figure prints 0.59.

## 2. What the authors published
The paper, a later short version and its appendix. No code. The three image files in the paper's source carry the stamp of Matplotlib, a
Python plotting library, so a program made them. The authors were not contacted. Searched on 23 December 2026:
- arXiv: the source of version 2 holds the text and three images.
- Pages of Catalini (22 December), Wu, Hui, UCLA and MIT: PDFs and a link to arXiv.
- GitHub: no repository. One reader's repository holds a copy of the paper's source; it was not used.
- DataCite (Harvard Dataverse, openICPSR, Zenodo, Dryad), Zenodo, Hugging Face: nothing.
- OSF refuses scripts and was not searched. One web search: nothing.

## 3. What was improved
- `improved/code/model.py`: the cost to automate, the cost to verify, the shares of tasks that can be automated, verified, or both, and the
  laws of motion of human experience and of alignment.
- `improved/code/run_figures.py`: Figures 1 to 3, and Proposition 1 on 200,000 simulated tasks while compute rises, experience falls, or
  both.
- `improved/code/read_figures.py` and `improved/code/settings.py`: the settings the paper does not state, read off its images.

## 4. How it was checked
By the agent that wrote the code, except the last point. The settings were frozen before the figures were drawn. The tolerance (4 percent)
and the points were set in the plan before any run. Running everything again from a clean copy gives the same files.
- The code: six tests pass, among them the paper's closed form for the automated share, a closed form for the experience path, a second
  solver, and the printed steady states.
- Proposition 1: holds in both simulated clouds of tasks. The paper proves it for any set of tasks, so this tests the code and not the
  paper. The automated share reaches 1 as compute grows. The verified share never passes the share people can afford to verify, and equals
  it in the limit. Example, with tasks spread evenly and experience falling as compute rises: everything is automated once compute doubles,
  and the verified share then falls from 0.557 to 0.431 to 0.313 as compute goes from 2 to 4 to 8.
- Figure 2: 33 of 33 readable points within 4 percent; largest gap 1.2 percent. Figure 3: 58 of 58; largest gap 0.5 percent. Points used to
  set a value are not counted. Points of one curve are not independent of one another. Four of the 58 repeat another curve, since two paths
  are the same before the policy step. Three more points could not be read: a hole in a dashed line, and the dot that marks the step. Seven
  of the 58 were read only after the first comparison, because the reader had skipped a stretch where two curves overlap; no setting
  changed.
- **One check failed.** Figure 1 prints a verified share of about 0.59. The simulated cloud fitted to that picture gives 0.550, a gap of 6.8
  percent. Nothing was changed after the miss. A likely explanation, which is an inference: the fit uses only the 353 markers that do not
  touch another one, and these lie more often at the thin edges of the cloud, so the fitted spread is too wide. The second check supports
  it. Made-up clouds with a spread of 1.5 to 1.6 (in logs) and a verified share near 0.6 were drawn and read in the same way. The reader
  found a spread of 2.1 to 2.2, and the fit to the authors' figure uses 2.2. This does not show which law the authors used.
- A second check, by another agent the same day (`improved/code/second_check.py`, results in `improved/out/second_check.txt`). It ran
  everything again with the same results and reread equations (19) to (25) on the pages of the paper: the code has the same equations. It
  solved the five curves of Figures 2 and 3 by hand, and they equal those of the code within 0.0005. It also tried automation that speeds up
  or slows down in Figure 2. With time to the power 1.25 or 0.75, the fixed-policy curve misses by 6 to 9 percent, against 0.4 percent at a
  constant speed. So the comparison could have failed. It found no error in the code.

## 5. What it does not do
- It does not prove the propositions. The paper does, on paper. A simulation shows them at work.
- It does not measure anything about the economy. No value here is an estimate.
- It does not reproduce the tasks drawn in Figure 1: their number and their law are not stated.
- It covers the core model (Section 5), not the fuller model of Sections 3 and 4.

## 6. Choices the paper does not state
The readings and values are in `improved/out/choices.tsv`.
- Read off Figure 2: depreciation 0.4, starting work time 0.8, starting stock 1.5, speed of automation 0.05, floor 0.6, steps at 0.38 and
  0.52.
- Read off Figure 3: drift sensitivity 0.6, start at a gap of 0.05 and alignment of 0.95, speed of the gap 0.2.
- Read off Figure 1: wage 0.5, budget 2.
- Each reading was rounded to the roundest value within two pixels. That automation and the gap rise at a constant speed is our choice; the
  curves agree with it.
- Two laws for the tasks. Cloud A follows equation (19): tasks spread evenly. Cloud B is fitted to the picture. In both, the time needed to
  verify follows a lognormal law fitted to the markers of Figure 1, since the paper states no law. The examples of section 4 depend on it.
- The simulations start from experience of 1. When compute and experience move together, experience is set to one over compute.
- The steps of Figure 2 come at the two dots of the figure. The text also gives a smooth rule for practice time (page 46), which the figure
  does not draw and the code does not use.
- About Figure 1. In the picture the tasks thin out to the right, which the even spread of equation (19) does not give. With the wage and
  axis drawn, an even spread at a compute of 1 allows a verified share of at most 0.5, so the printed 0.59 comes from another law of tasks
  or another scale.

## 7. How to get the data
None. The model uses no data. The images are in the paper's source archive on arXiv; the repository holds only the readings.

## 8. How to run it
Python 3 with numpy, scipy, matplotlib and pillow (versions in `requirements.txt`). From the folder `improved/`:

    pip install -r requirements.txt
    python3 code/settings.py        # settings from the readings
    python3 code/run_figures.py     # the three figures and Proposition 1
    python3 code/checks.py          # ends with one FAIL, explained in section 4
    python3 code/second_check.py

They take seconds and need no input. To read the images again, save the three PNG files of the paper's source in a folder and run `python3
code/read_figures.py <that folder> out` first.

## 9. Files
Everything is in `improved/`.
- `code/`: the six scripts named in `improved/README.md`.
- `out/`: the readings, the choices, the series, the checks and the drawing. `out/first-reading/` keeps the first reading of the images,
  whose faults (legend lines and neighbouring curves mixed in) were corrected before the model was run, and the readings as they stood at
  the first comparison, whose result is in `out/checks-first-run.txt`.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change. Figure 1, 0.550 against 0.59 (6.8 percent below), falls within the band. No match with the paper's main output is claimed, since that output is a statement in words.
