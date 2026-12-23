# Implied labor productivity gain in the January 2026 Anthropic Economic Index report

Code written for a census of analyses of AI and the US economy. It rebuilds one result of "Anthropic Economic Index
report: Economic primitives" (Appel and others, 15 January 2026, chapter 4): the implied gain in US labor productivity
falls from 1.8 to 1.2 percentage points a year on Claude.ai usage, and to 1.0 on API traffic, once task success is
included. It is not the authors' code, and one input is a stand-in. It gives 1.22 and 1.09: the first
matches, the second does not. See [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Corrected on 23 December 2026. The first version divided the ten-year gain by ten and gave 1.29 and 1.15. The default now
compounds: `(1 + gain)^(1/10) - 1`. The evidence is in the report, under "Correction".

## Scripts
- `code/00_fetch.py` downloads five public files at one fixed revision and checks their sha256.
- `code/usage.py` reads a usage file into one row per O*NET task. `code/link.py` links those tasks to the time shares.
- `code/chain.py` computes the gain: task gain, occupation gain, wage-bill weights, sum, yearly rate, success adjustment, CES version.
- `code/run.py` runs the default, the variants and the substitution values. It writes `out/results.csv`.
- `code/02_link_check.py` counts the linked tasks. `code/03_descriptive_checks.py` compares the usage files with
  numbers printed in the report.
- `code/04_second_implementation.py` computes the four main numbers again, sharing no code with the rest.
- `code/05_read_figures.py` reads the plotted points of Figures 4.1, 4.3, 4.4 and 4.6 from the report's PDF (needs PyMuPDF). It makes `out/figure_points.csv`, which is not in this repository (see Data).
  `code/06_figure_checks.py` compares them with the data files, the time statistic, the stand-in and the CES curve.
- `code/07_other_choices.py` gives the main numbers under the remaining choices, one change at a time.
- `test/test_chain.py` runs the functions on made-up tables with known answers. It writes passed or failed only.

## Data (not in this repository)
Nothing of the authors is kept here, and no data file. `inputs/SOURCES.tsv` lists every input with its address, size and sha256.

    inputs/aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv   94.1 MB   fetched by code/00_fetch.py
    inputs/aei/aei_raw_1p_api_2025-11-13_to_2025-11-20.csv      41.5 MB   fetched
    inputs/timeshare/robot_exposure_tasks.csv                   99.5 MB   fetched (the stand-in: time shares of another, later study)
    inputs/onet/onet_task_statements_20_1.csv                    3.7 MB   fetched
    inputs/onet/task_matches.csv                                 4.7 MB   fetched
    inputs/oews/national_M2024_dl.csv                            0.3 MB   by hand, see below

About 244 MB in all. `python3 code/00_fetch.py inputs` downloads the first five from the Hugging Face deposit of the
publisher (https://huggingface.co/datasets/Anthropic/EconomicIndex) at one fixed revision, and stops if a sha256 differs.

**Wages and employment (BLS).** The file is the national table of the Occupational Employment and Wage Statistics survey,
May 2024. Download it in a browser from https://www.bls.gov/oes/tables.htm (May 2024, national, "all data": a zip with
`national_M2024_dl.xlsx`). The site refuses scripts. The run used a csv copy of that sheet posted by a third party, with the
sha256 `0f39a3dcd12de258edb8874d47e7225c96445b8d573d0cdedb2a52af844ba055` (279,174 bytes, 1,403 data rows). Its detailed
rows add up to 154,186,300 jobs, against 154,187,380 in the file's own national total. If you save the sheet as csv yourself,
keep the column names and the text form of the cells. The hash will differ, and `code/run.py` reads the `.xlsx` too, but only
the csv form was run.

**Points read from the report's figures.** `out/figure_points.csv` (about 74 kB) holds coordinates read from the report's
own figures. It is left out of this repository, and it is in `.gitignore`. `code/05_read_figures.py` makes it from the
PDF edition of the report (PyMuPDF needed):

    https://assets.claude.com/096d94c1a91c6480806d8f24b2344c7e2a4bc666.pdf     7.3 MB, sha256 in inputs/SOURCES.tsv
    python3 code/05_read_figures.py report.pdf out/figure_points.csv

Only `code/06_figure_checks.py` needs it. Without the file it stops with a message that says how to make it. The other
scripts and the tests do not need it. `out/figure_checks.txt` and `out/checks.txt` keep the comparisons made from it.

## Run
Python 3.11, pandas 2.2.3, numpy 1.26.4 (openpyxl too, for the .xlsx). Under a minute once the inputs are in place.
From this folder:

    python3 code/00_fetch.py inputs
    python3 test/test_chain.py
    python3 code/02_link_check.py inputs        # needs the .csv form of the OEWS file
    python3 code/03_descriptive_checks.py inputs
    python3 code/run.py inputs out
    python3 code/04_second_implementation.py inputs   # needs the .csv form
    python3 code/05_read_figures.py report.pdf out/figure_points.csv   # needs the report PDF and PyMuPDF
    python3 code/06_figure_checks.py inputs out       # needs the .csv form and out/figure_points.csv
    python3 code/07_other_choices.py inputs           # needs the .csv form

## Switches (arguments of `chain.run`)
`min_records` (200), `stat` (median or mean), `zero` (mean or none, for tasks whose median time with AI is zero),
`rules` (1 to 4, how far to link), `success`, `sigma`, `time_weights` (False gives equal time per task),
`annual` (compound, or divide for the ten-year gain divided by ten, the default until 23 December 2026).
Every choice the report leaves open is in `out/choices.tsv`. Every comparison is in `out/checks.txt`.
