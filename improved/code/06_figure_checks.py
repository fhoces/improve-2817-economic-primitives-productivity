"""Compare the published files, our time statistic, the stand-in time shares and the substitution curve with the points the report plots.
Usage: python3 06_figure_checks.py <inputs folder> <out folder>   (needs out/figure_points.csv and out/results.csv)"""
import sys, pathlib
import numpy as np
import pandas as pd
import chain
from link import link, norm
from usage import FILES, load, task_table

R, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
for need in ("figure_points.csv", "results.csv"):
    if not (O / need).exists():
        sys.exit(f"{O / need} is missing. " + ("It holds the points plotted in the report's figures and is not in this repository. "
                 "Make it from the report's PDF: python3 code/05_read_figures.py report.pdf out/figure_points.csv (README, section Data)."
                 if need == "figure_points.csv" else "Make it first: python3 code/run.py inputs out."))
P = pd.read_csv(O / "figure_points.csv")
T = {n: task_table(load(R / f)) for n, f in FILES.items()}
statements = pd.read_csv(R / "onet/onet_task_statements_20_1.csv", dtype=str)
matches = pd.read_csv(R / "onet/task_matches.csv", dtype=str)
oews = pd.read_csv(R / "oews/national_M2024_dl.csv", dtype=str)
shares = pd.read_csv(R / "timeshare/robot_exposure_tasks.csv", usecols=["onetsoc_code", "task_id", "task_statement", "time_share"], dtype={"task_id": str})


def bins(x, y):
    """Means in 20 equal-sized groups of x, as in the report (chapter 2, note 2)."""
    q = pd.qcut(x.rank(method="first"), 20, labels=False)
    return np.column_stack([x.groupby(q).mean(), y.groupby(q).mean()])


def printed(figure, name):
    return P[(P.figure == figure) & (P.platform == name)].sort_values("x")[["x", "y"]].values


print("A. Binned points of Figures 4.1 and 4.3 (tasks with 100 or more records). Largest gap over the 20 points")
for name, t in T.items():
    k = t[t.records >= 100].assign(success=lambda d: d.success.fillna(0))
    med, mean = k.alone_h_median / k.with_ai_h_median, k.alone_h_mean / k.with_ai_h_mean
    ok = np.isfinite(med) & (med > 0)
    fig = printed("4.1 speedup by schooling", name)
    for lab, s in (("median times, zero medians left out", med[ok]), ("median times, zero medians take means", med.where(ok, mean)), ("mean times", mean)):
        b = bins(k.school[s.index], np.log(s))
        print(f"  4.1 speedup  {name:9s} {lab:38s} {len(s)} tasks   {100 * np.abs(np.exp(b[:, 1]) / fig[:, 1] - 1).max():5.1f} percent")
    for figure, x in (("4.1 success by schooling", k.school), ("4.3 success by hours alone", k.alone_h_mean)):
        print(f"  {figure:27s} {name:9s} {len(k)} tasks   {np.abs(bins(x, 100 * k.success)[:, 1] - printed(figure, name)[:, 1]).max():.2f} percentage points")

print("B. Figure 4.4, Claude.ai, tasks with 15 or more records")
f44 = printed("4.4 effective coverage by task coverage", "Claude.ai")
k = T["Claude.ai"]
seen = set(k.index)
cover = 100 * statements.Task.map(lambda s: norm(s) in seen).groupby(statements["O*NET-SOC Code"]).mean()
print(f"  occupations plotted {len(f44)}; in the O*NET 20.1 file {len(cover)}; in the stand-in (O*NET 29.3) {shares.onetsoc_code.nunique()}")
print(f"  task coverage, O*NET 20.1, exact text: largest gap over all occupations {np.abs(np.sort(cover.values) - np.sort(f44[:, 0])).max():.4f} points")
L = link(k.index, statements, shares, matches)
g = chain.rows_gain(pd.DataFrame({"gain": k.success.fillna(0), "records": k.records}), L, len(shares))
eff = 100 * (shares.time_share * g).groupby(shares.onetsoc_code).sum()
n29 = pd.Series(np.isin(np.arange(len(shares)), L.row)).groupby(shares.onetsoc_code).mean() * 100
print(f"  effective coverage, mean over occupations: report {f44[:, 1].mean():.2f}, stand-in shares {eff.mean():.2f} percent (the report also uses task frequency; this does not)")
for lo, hi in ((0, 10), (10, 20), (20, 40), (40, 60), (60, 101)):
    a, b = f44[(f44[:, 0] >= lo) & (f44[:, 0] < hi), 1], eff[(n29 >= lo) & (n29 < hi)]
    print(f"    task coverage {lo:2d} to {min(hi, 100):3d}: report {a.mean():5.1f} ({len(a)} occupations), stand-in {b.mean():5.1f} ({len(b)})")
LABELS = (("Radiologists", "29-1224.00", 10.3), ("Data Entry Keyers", "43-9021.00", 22.2), ("Medical Transcriptionists", "31-9094.00", 40.0), ("Microbiologists", "19-1022.00", 50.0),
          ("Clergy", "21-2011.00", 57.1), ("Software Developers, Applications", "15-1252.00", 66.7), ("Database Architects", "15-1243.00", 72.2), ("Psychology Teachers", "25-1066.00", 92.6))
FIG = {10.3: 34.6, 22.2: 54.3, 40.0: 50.8, 50.0: 23.0, 57.1: 53.1, 66.7: 54.8, 72.2: 61.1, 92.6: 69.4}     # the eight labelled points of Figure 4.4
for title, code, x in LABELS:
    print(f"    {title:34s} report {FIG[x]:5.1f}   stand-in {eff[code]:5.1f}")

print("C. Figure 4.6: ours over the plotted value")
res = pd.read_csv(O / "results.csv")
res = res[res.variant == "default"]
for adj, figure in ((False, "4.6 not adjusted"), (True, "4.6 success adjusted")):
    for name in T:
        q = P[(P.figure == figure) & (P.platform == name)].set_index("x").y
        ours = res[(res.platform == name) & (res.success_adjusted == adj)].set_index("sigma").pp_per_year
        print(f"  {figure:21s} {name:9s} " + "  ".join(f"{s:g}: {ours[s]:.3f}/{q[s]:.3f}={ours[s] / q[s]:.2f}" for s in q.index))

print("C2. The same ratio under the two annual rules, at an elasticity of 0.5 and of 2, with this code's links and with exact-text links only")
for lab, rules in (("all four linking rules", 4), ("exact text only", 1)):
    for adj, figure in ((False, "4.6 not adjusted"), (True, "4.6 success adjusted")):
        for name, t in T.items():
            q = P[(P.figure == figure) & (P.platform == name)].set_index("x").y
            r = {a: [chain.run(t, shares, statements, matches, oews, success=adj, sigma=s, rules=rules, annual=a)[0] / q[s] for s in (.5, 2)] for a in ("compound", "divide")}
            print(f"  {lab:22s} {figure:21s} {name:9s} " + "   ".join(f"{a}: {x:.2f} to {y:.2f} ({100 * (y / x - 1):+.1f} percent)" for a, (x, y) in r.items()))

print("D. What the ratio of part C would look like, by elasticity, if used tasks had 10 percent too much time (the rest of the occupation takes it)")
bill = chain.wage_bill(oews)
W = chain.occupation_weights(shares.onetsoc_code, bill)
for name, t in T.items():
    k = t[t.records >= 200]
    L = link(k.index, statements, shares, matches)
    hit = pd.Series(np.isin(np.arange(len(shares)), L.row))
    total, used = (x.groupby(shares.onetsoc_code).transform("sum") for x in (shares.time_share, shares.time_share * hit))
    rest = (total - used).where(lambda r: r > 1e-9)
    less = shares.assign(time_share=np.where(hit, .9 * shares.time_share, (shares.time_share * (total - .9 * used) / rest).fillna(0)))
    for adj in (False, True):
        g = chain.rows_gain(pd.DataFrame({"gain": chain.task_gain(k) * (k.success if adj else 1), "records": k.records}), L, len(shares))
        print(f"  {'success adjusted' if adj else 'not adjusted':17s} {name:9s} " + "  ".join(
            f"{s:g}: {chain.aggregate(shares, g, W, s)[0] / chain.aggregate(less, g, W, s)[0]:.2f}" for s in (.5, .75, 1, 1.25, 1.5, 2)))
