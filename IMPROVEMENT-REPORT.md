# Improvement report: Anthropic Economic Index report: Economic primitives

| | |
|---|---|
| Study | Anthropic Economic Index report: Economic primitives |
| Authors | Ruth Appel, Maxim Massenkoff, Peter McCrory, Miles McCain, Ryan Heller, Tyler Neylon and Alex Tamkin (Anthropic), 2026 |
| Version used | The report of 15 January 2026, https://www.anthropic.com/research/anthropic-economic-index-january-2026-report. Pages below are those of its PDF edition |
| Census score before | 3 of 6: aggregated data files published, no code that makes the report's results |
| Census score after | 5 of 6 since 29 December 2026 (matches, from processed data or inputs as printed), under the match rule of that date: within 10 percent of the printed number (note of 29 December 2026 below). Before: 4 of 6: the chain runs to the main result and misses it; marks "our code", "stand-in data" |
| Date | 21 December 2026, second check the same night. Corrected on 23 December 2026: see "Correction" below |
| Done by | Claude Opus 5.6 (searches, plan, code, checks and report), under the census project's improvement protocol. The second check was done by another run of the same model, and so was the correction |
| Cost | 5.63 dollars at API list prices: 2.52 for the searches, plan, code and checks of 21 December and 3.11 for the second check the same night |

## 1. Summary
The authors published per-task summaries of the conversations behind the report, but no code, and not the share of
working time each task takes. This work adds code from those files to the main result. In place of the missing time
shares it uses those of another study, on robots, which the same publisher released eight months later. The chain runs
and matches one of the two main numbers: 1.22 percentage points a year for Claude.ai against the printed 1.2, but 1.09 for
API traffic against 1.0. Both must match, so this is level 4 of 6.

## Correction (23 December 2026)
**What was wrong.** The first version turned the ten-year gain into a yearly rate by dividing it by ten. The evidence says
that the authors compound: the yearly rate is the constant growth that adds up to the gain over ten years. The reason given
for dividing was also wrong. It was that the earlier note's 1.08 (total factor productivity) is 0.6 times its 1.8 (labor
productivity). That is true under either rule, so it says nothing about which one was used.

**The evidence.** Neither the report nor the earlier note states the rule, so it is inferred.

- Figure 7 of the earlier note (p. 15 of its PDF edition) prints, for the whole economy, a gain of 0.196 and 1.80 percent a
  year. Compounding gives 1.80 for a gain between 0.1955 and 0.1959, which rounds to 0.196. Division by ten gives 1.96.
- This report says that it proceeds "as before" (p. 53, note 7).
- With every task counted, this report gives "roughly 5" (p. 53, note 6). This code gives 5.07 compounded and 6.39 divided.

**Evidence that points the other way.** With division by ten, the ratio of our numbers to the curves of Figure 4.6 is almost
the same at every elasticity: after success it changes by less than 1 percent from 0.5 to 2. With compounding it falls by 4
percent. This was not taken as decisive, because the ratio also depends on inputs that are not the authors'. With exact-text
links only, it rises by 3 to 7 percent under compounding and by 7 to 11 percent under division (`out/figure_checks.txt`, part C2).

**What changed.** Compounding is now the default. Division by ten stays as a named choice.

| Percentage points a year | Report (p. 48) | Before: divided by ten | Now: compounded |
|---|---|---|---|
| Claude.ai, with success | 1.2 | 1.29 | 1.22 |
| API, with success | 1.0 | 1.15 | 1.09 |
| Claude.ai, before success | 1.8 | 1.97 | 1.82 |
| API, before success | 1.8 | 2.31 | 2.10 |

The gap was known when this was corrected, and the correction makes it smaller. It rests on the values the authors print, not
on the smaller gap. The first version also listed a choice called "ten years compounded". It used another formula, exp(gain / 10) - 1, which gives
1.98 for the 0.196 of Figure 7. It is now named by its formula. A test fails if the default goes back to division.

**What did not change.** The level stays 4 of 6, because the API number still misses. No other default was changed.

## 2. What the authors published
The report, an online appendix with the prompts, a documentation file, and two data files with counts, times and success
rates per task (huggingface.co/datasets/Anthropic/EconomicIndex, folder release_2026_01_15). Places searched for more on
21 December 2026:

- Hugging Face: the full file list today, and this folder as first uploaded. No code for this report. The code of the
  September 2025 report is in the same deposit. It makes that report's results and does not count here.
- GitHub: two title phrases, the publisher's organization, and the accounts found under four authors' names. Nothing by
  the authors. Some repositories by readers of the data exist. They were not opened.
- OSF: nothing. Harvard Dataverse: one deposit, of another paper. Zenodo: 38 records, the first 20 read by title, none
  by the authors.
- openICPSR: not searched. The site answered with an error.
- The pages of this report, of the earlier productivity note and of four later reports: no code link.

## 3. What was improved
- `code/chain.py`, `code/link.py` and `code/usage.py` turn the per-task files into the productivity number. Each task's
  gain is the log of time alone over time with AI. Gains are weighted by the task's share of its occupation's time and
  the occupation's share of the US wage bill (pp. 48 and 53, notes 7 to 9). The sum is the gain over ten years, and it is
  turned into a yearly rate by compounding. The success adjustment multiplies each task's gain by its success rate. The version with task substitution (Figure 4.6) is included.
- Stand-in for the unpublished time shares: the column `time_share` of the task file published on 30 September 2026 with
  "What work can robots do?" (Legate-Yang and Massenkoff; Massenkoff is an author of both). It is not the authors' input. Both are Claude's guesses of the
  weekly hours a typical worker spends on each task. Nobody measured them. They differ in four ways:
  - The later ones come from Claude Opus 5. The earlier note does not name the model behind its time shares.
  - The later prompt counts each hour under one task only and sets aside hours that fit no task. The earlier prompt asks
    for each task on its own and rescales the total afterwards.
  - The list of tasks is O*NET 29.3, with 923 occupations. The report uses O*NET 20.1, with 974 (Figure 4.4).
  - The one example printed in the earlier note differs. Programmers spend 23 percent of their time writing and
    maintaining code and 15 percent analyzing and rewriting programs there. The closest tasks here have 8.75 and 22.5 percent.
- `code/05_read_figures.py` and `code/06_figure_checks.py` compare the files and the method with the points the report
  plots in Figures 4.1, 4.3, 4.4 and 4.6.

## 4. How it was checked
The agent that wrote the code ran the checks on 21 December 2026. Later that night a second run repeated them in a separate
copy, with the same outputs, and added the comparison with the figures. Everything was run again for the correction of
23 December. The pairs of numbers are in `out/checks.txt`.

- **Main result: failed, one of two numbers matches.** Rule: both numbers within 4 percent of the printed ones, or equal
  after rounding.

| Percentage points a year | Report (p. 48) | Here | Gap |
|---|---|---|---|
| Claude.ai, with success | 1.2 | 1.22 | +2% |
| API, with success | 1.0 | 1.09 | +9% |
| Claude.ai, before success | 1.8 | 1.82 | +1% |
| API, before success | 1.8 | 2.10 | +17% |

- **Direction: passed.** The success adjustment lowers the gain by 33 percent on Claude.ai (33 from the printed
  numbers) and by 48 percent on the API (44).
- **Reading of the data files: passed.** Top ten tasks 24 and 32 percent, success 67 and 49 percent, time alone 3.1 and
  1.7 hours, time with AI 15.4 minutes on Claude.ai (pp. 5, 25, 26).
- **Finer descriptive numbers: five of six passed.** Speedups of 9 and 12 (p. 39), success of 66 percent at 16 years of
  schooling (p. 39), and 50 percent success at 3.5 and about 19 hours (p. 42) are reproduced. Success under 12 years of
  schooling is 69.1 percent against 70. The first version of this check gave 18.2 hours instead of 18.9. It left out a
  task with no success on record. That is corrected and has a test. It did not touch the main result.
- **Points of the figures: passed, with one exception.** Median times give all 20 Claude.ai points of the speedup panel
  (Figure 4.1) within 0.3 percent. Mean times miss by up to 34 percent. The 80 success points of Figures 4.1 and 4.3 are
  within 0.4 of a percentage point. The share of tasks covered is exact for all 974 occupations of Figure 4.4. The
  exception is the API speedup panel, explained in section 6.
- **Task substitution: one of four passed** (pp. 50 and 51): 0.79 against 0.8 for Claude.ai at an elasticity of 0.5,
  with success. At 1.5, before success, Claude.ai is inside the printed range (2.23, range 2.2 to 2.6) and the API is not (2.88).
- **Every task counted, no threshold: passed.** 5.07 on Claude.ai against "roughly 5" (p. 53, note 6).
- **Code: passed.** Thirteen tests on made-up tables with known answers, and a second implementation that gives the same
  four numbers.

What is left is a gap on the API. Where it comes from is not settled:

- The API number is already too high before success enters (2.10 against 1.8). So the success step is not the main source.
- The 38 API tasks with a zero median (section 6) explain part of it. Without their gain the API numbers are 1.96 before
  success and 1.01 after. The first is still 9 percent too high.
- On Figure 4.6 the API gap after success falls from 15 percent at an elasticity of 0.5 to 10 percent at 2. Too much time on the tasks
  that AI does would give a similar fall (part D of `out/figure_checks.txt`). How much each occupation counts could do so too.
- The stand-in gives the same average share of working time that AI can do as Figure 4.4, 13.3 percent, over all
  occupations. Single occupations differ, for example 46 percent against 35 for radiologists. Figure 4.4 also uses how
  often a task is done, so this is a rough test.

These are possible reasons, not findings. The first version said that the gap was nearly the same proportion at every
elasticity, and concluded that the weight of each occupation was the main source. That rested on division by ten and is
withdrawn.

## 5. What it does not do
- It does not show an error in the report. The time shares are not the authors', and their shares and their weights by
  occupation would be needed to tell where the gap comes from.
- It does not start from the conversations. They are private, and Claude labelled them.
- It does not test whether Claude's time and success estimates are right, or whether 1.2 is a good forecast.
- The 1.8 is not an independent finding of the report. So our 1.82 on Claude.ai is a check of this code and its stand-in, not of the claim. The authors chose their 200-record threshold because it gives
  1.8 on Claude.ai (p. 52, note 6).

## 6. Choices the paper does not state
The full list is in `out/choices.tsv`. All defaults were fixed before the productivity number was
computed, except the annual rate, corrected on 23 December. The ones that move it (Claude.ai, API; default 1.22, 1.09):

- Annual rate: compounded, inferred from Figure 7 of the earlier note. Division by ten gives 1.29, 1.15.

- Median times per task, as in the earlier note. Figure 4.1 confirms it. Means give 1.35, 1.12.
- 38 API tasks have a median time with AI of zero, so their speedup is undefined. Here they use their mean times. The
  second check found that the API points of Figure 4.1 match only when such tasks are left out, and note 9 (p. 53) gives
  no change to tasks without an observed speedup. That gives 1.22, 1.01. Both numbers would then match the printed ones.
  This is not the default and does not count as a match: the choice would now be made knowing the outcome. The report does
  not say how these tasks enter the sum, so the choice fixed before the result was kept.
- Tasks are linked across O*NET editions by text, punctuation, task number and the publisher's crosswalk. This links
  549 of 578 Claude.ai tasks and 412 of 435 API tasks. Exact text only gives 0.97, 0.92.
  The same team used exact text in its March 2026 study on the labor market, to another edition, and replaced it later.
  In the report itself every task is on the older list, so none is lost.
- Time shares: the stand-in. Equal time for every task of an occupation gives 0.78, 0.63.
- The other choices move the numbers by 0.07 at most (`out/other_choices.txt`).

## 7. How to get the data
The repository holds no data. The points read from the report's figures (`out/figure_points.csv`) are left out too.

- Usage files, time shares, O*NET 20.1 statements and the crosswalk: public, fetched by `code/00_fetch.py` at a fixed
  revision with hashes checked (addresses, sizes and sha256 in `inputs/SOURCES.tsv`).
- Occupational employment and wages, May 2024, national: public, from the Bureau of Labor Statistics. Download it in a
  browser, because the site refuses scripts, from https://www.bls.gov/oes/tables.htm (May 2024, national, "all data": a zip
  with `national_M2024_dl.xlsx`). This run used a csv copy of that sheet posted by a third party, 279,174 bytes, sha256
  `0f39a3dcd12de258edb8874d47e7225c96445b8d573d0cdedb2a52af844ba055`. Its detailed rows add up to 154,186,300 jobs,
  against 154,187,380 in the file's own national total.
- Points read from the report's figures: `code/05_read_figures.py` makes `out/figure_points.csv` from the PDF edition of the
  report (https://assets.claude.com/096d94c1a91c6480806d8f24b2344c7e2a4bc666.pdf, 7.3 MB). Only
  `code/06_figure_checks.py` needs it, and it stops with a message when the file is absent.
- The authors' time shares: not published. The data page gives econ-research@anthropic.com for questions.

## 8. How to run it
Python 3.11, pandas 2.2.3, numpy 1.26.4. The inputs are about 244 MB: the two usage files 94.1 and 41.5 MB, the time shares
99.5 MB, the O*NET files 3.7 and 4.7 MB, the BLS file 0.3 MB. With the inputs in place, it takes under a minute.

From the folder `improved/`:

    python3 code/00_fetch.py inputs
    python3 test/test_chain.py
    python3 code/03_descriptive_checks.py inputs
    python3 code/run.py inputs out
    python3 code/05_read_figures.py report.pdf out/figure_points.csv
    python3 code/06_figure_checks.py inputs out
    python3 code/07_other_choices.py inputs

The fifth command needs the report PDF and PyMuPDF. The sixth needs its output. The README of `improved/` lists the rest.

## 9. Files
- `code/`: the scripts. `test/`: the tests, with passed or failed only. `inputs/SOURCES.tsv`: address, size and sha256 of every input.
- `out/`: `results.csv` (all variants), `run.txt`, `descriptive.txt`, `second.txt`, `checks.txt`, `choices.tsv`,
  `link_check.txt`, `figure_checks.txt`, `other_choices.txt`. `figure_points.csv` (points read from the report's figures) is
  not kept here: `code/05_read_figures.py` makes it.
- `README.md`: what each script does, the input layout and the switches.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. This report was written under the earlier rule (within 4 percent, and in some cases rounding to the printed digits). Nothing in the code or the outputs changed. 1.22 against 1.2 and 1.09 against 1.0 (9 percent above) are both within 10 percent: a match, on time shares of a later release of the same publisher that stand in for the unpublished ones.

29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).
