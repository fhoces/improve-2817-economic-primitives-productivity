# Improvement of "Anthropic Economic Index report: Economic primitives" (Appel, Massenkoff, McCrory, McCain, Heller, Neylon and Tamkin)

Anthropic, 15 January 2026, chapter 4.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 29 December 2026: 5 of 6.** The census project's match rule changed that day to within 10 percent of the printed number, with no rounding condition; see the note of that date at the end of the report. 29 December 2026: level 4 to 5, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written
from the report by the census project, that computes the implied gain in US labor productivity (1.2 percentage points a year on
Claude.ai usage, 1.0 on API traffic) from the per-task files the authors published. One input is a stand-in, because the
authors did not publish their time shares. The chain runs. It gives 1.22 on Claude.ai, which matches, and 1.09 on the API, which does not.
It was corrected on 23 December 2026: the ten-year gain is now compounded into a yearly rate, not divided by ten (before: 1.29 and
1.15). See "Correction" in the report. Everything is in
`improved/`. It holds none of the authors' materials, no input data and no points read from the report's figures.

## Where to get the original materials

- **The report**: https://www.anthropic.com/research/anthropic-economic-index-january-2026-report. The PDF edition, whose pages
  the report cites, is https://assets.claude.com/096d94c1a91c6480806d8f24b2344c7e2a4bc666.pdf.
- **The authors' files** (usage counts, times and success rates per task, as published): the dataset
  https://huggingface.co/datasets/Anthropic/EconomicIndex, folder `release_2026_01_15`. The authors published no code and no
  time shares for this report. Section 2 of the report lists the places searched.
- **Stand-in time shares** (another study by the same publisher, 30 September 2026, CC BY 4.0): the file
  `robot_exposure/robot_exposure_tasks.csv` in the same dataset.
- **O*NET 20.1 task statements and the crosswalk to 27.2**: files of the same dataset (addresses in `improved/inputs/SOURCES.tsv`).
- **Wages and employment**: Bureau of Labor Statistics, Occupational Employment and Wage Statistics, May 2024, national,
  https://www.bls.gov/oes/tables.htm. Download in a browser, because the site refuses scripts. Details and the sha256 of the
  copy used are in `improved/README.md`.
- **The authors' conversations and their time shares**: not public.

## Running

Python 3.11 with pandas, numpy and openpyxl (PyMuPDF only for the figure points). About 244 MB of inputs. From `improved/`:

    python3 code/00_fetch.py inputs        # five public files, sha256 checked; the BLS file is added by hand
    python3 test/test_chain.py             # made-up tables with known answers
    python3 code/run.py inputs out         # the productivity numbers and variants
    python3 code/03_descriptive_checks.py inputs

The points read from the report's figures are made by `code/05_read_figures.py` from the PDF and are not in this repository.
The full list of commands is in `improved/README.md`.
