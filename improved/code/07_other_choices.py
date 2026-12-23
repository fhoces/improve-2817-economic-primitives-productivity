"""Diagnostics: the main numbers under the choices of out/choices.tsv that run.py does not vary. One change at a time. No default depends on this."""
import sys, pathlib
import numpy as np
import pandas as pd
import chain
from link import link
from usage import FILES, load, task_table

R = pathlib.Path(sys.argv[1])
statements = pd.read_csv(R / "onet/onet_task_statements_20_1.csv", dtype=str)
matches = pd.read_csv(R / "onet/task_matches.csv", dtype=str)
shares = pd.read_csv(R / "timeshare/robot_exposure_tasks.csv", usecols=["onetsoc_code", "task_id", "task_statement", "time_share"], dtype={"task_id": str})
bill = chain.wage_bill(pd.read_csv(R / "oews/national_M2024_dl.csv", dtype=str))
raw = {n: load(R / f) for n, f in FILES.items()}
T = {n: task_table(g) for n, g in raw.items()}
CUT = {id(T[n]): .0002 * g[(g.facet == "onet_task") & (g.variable == "onet_task_count")].value.sum() for n, g in raw.items()}      # all records, classified or not
W = chain.occupation_weights(shares.onetsoc_code, bill)
soc = pd.Series(W.index, index=W.index).str[:7].map(lambda c: chain.OEWS_COMBINED.get(c, c))
first = W.groupby(soc).transform("sum").where(~soc.duplicated(), 0.0)
performers = ["27-2011", "27-2031", "27-2042", "27-2091", "27-2099"]


def go(t, adjusted, cut=200, shared="weighted", w=W, annual="compound"):
    k = t[t.records >= cut]
    gain = chain.task_gain(k) * (k.success.fillna(0) if adjusted else 1)
    L = link(k.index, statements, shares, matches)
    if shared == "weighted":
        g = chain.rows_gain(pd.DataFrame({"gain": gain, "records": k.records}), L, len(shares))
    else:
        x = L[L.row >= 0].merge(gain.rename("gain"), left_on="task", right_index=True).groupby("row").gain.max()
        g = np.zeros(len(shares)); g[x.index] = x
    return chain.aggregate(shares, g, w, annual=annual)[0]


def show(label, f):
    v = [f(T[n], a) for n in T for a in (False, True)]
    print(f"{label:58s} Claude.ai {v[0]:.3f} / {v[1]:.3f}   API {v[2]:.3f} / {v[3]:.3f}")


print("Percentage points a year, before / after the success adjustment")
show("default", go)
show("threshold 0.02 percent of the platform's exact total", lambda t, a: go(t, a, cut=CUT[id(t)]))
show("two usage tasks on one row: the larger gain", lambda t, a: go(t, a, shared="largest"))
show("O*NET codes on one OEWS code: the first takes all", lambda t, a: go(t, a, w=first))
show("wage bill of occupations with a task list only", lambda t, a: go(t, a, w=W / W.sum()))
show("five performer occupations left out", lambda t, a: go(t, a, w=chain.occupation_weights(shares.onetsoc_code, bill.drop(performers))))
show("annual rate: ten-year gain divided by ten", lambda t, a: go(t, a, annual="divide"))
show("annual rate: exp(ten-year gain / 10) - 1", lambda t, a: 100 * (np.exp(go(t, a, annual="divide") / 100) - 1))
print("Success as yes over yes plus no: the two answers add up to all records of a task, so nothing changes. Largest gap:",
      f"{max((t.n_yes.fillna(0) + t.n_no.fillna(0) - t.records)[t.records >= 200].abs().max() for t in T.values()):.0f} records")
print("O*NET occupations with no wage bill in OEWS (weight zero):", ", ".join(W[W == 0].index))
