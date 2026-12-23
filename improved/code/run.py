"""Default run, variants and figures against the report. Usage: python3 run.py <inputs folder> <output folder>"""
import sys, pathlib
import pandas as pd
from usage import FILES, load, task_table
import chain

R, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
statements = pd.read_csv(R / "onet/onet_task_statements_20_1.csv", dtype=str)
matches = pd.read_csv(R / "onet/task_matches.csv", dtype=str)
shares = pd.read_csv(R / "timeshare/robot_exposure_tasks.csv", usecols=["onetsoc_code", "occupation_title", "task_id", "task_statement", "time_share"], dtype={"task_id": str})
csv, xlsx = R / "oews/national_M2024_dl.csv", R / "oews/national_M2024_dl.xlsx"
oews = pd.read_csv(csv, dtype=str) if csv.exists() else pd.read_excel(xlsx, dtype=str)
tables = {n: task_table(load(R / f)) for n, f in FILES.items()}

VARIANTS = {"default": {}, "times: mean for every task": dict(stat="mean"), "zero medians: no gain": dict(zero="none"),
            "linking: exact text only": dict(rules=1), "equal time per task (no stand-in)": dict(time_weights=False),
            "no threshold (15 or more records)": dict(min_records=0),
            "annual rate: divided by ten": dict(annual="divide")}
rows = []
for v, kw in VARIANTS.items():
    for n, t in tables.items():
        for s in (False, True):
            rows.append((v, n, 1.0, s, chain.run(t, shares, statements, matches, oews, success=s, **kw)[0]))
for sig in (0.5, 0.75, 1.25, 1.5, 2.0):
    for n, t in tables.items():
        for s in (False, True):
            rows.append(("default", n, sig, s, chain.run(t, shares, statements, matches, oews, success=s, sigma=sig)[0]))
res = pd.DataFrame(rows, columns=["variant", "platform", "sigma", "success_adjusted", "pp_per_year"])
res.to_csv(O / "results.csv", index=False, float_format="%.4f")
w = res.pivot_table(index=["variant", "sigma"], columns=["platform", "success_adjusted"], values="pp_per_year", sort=False)
print(w.round(3).to_string())
_, c = chain.run(tables["Claude.ai"], shares, statements, matches, oews)
names = shares.drop_duplicates("onetsoc_code").set_index("onetsoc_code").occupation_title
top = (100 * c / c.sum()).groupby(c.index.str[:7]).sum().nlargest(8)
print("Share of the Claude.ai ten-year gain (percent):", {names.get(k + ".00", k): round(x, 1) for k, x in top.items()})
