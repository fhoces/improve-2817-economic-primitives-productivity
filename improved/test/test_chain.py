# MADE UP, FOR EXECUTION ONLY: every table below is invented; the known answers are worked by hand from the invented values.
import sys, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "code"))
import chain
from link import link

shares = pd.DataFrame({"onetsoc_code": ["11-0001.00", "11-0001.00", "11-0002.00", "11-0002.01"], "task_id": ["1", "2", "3", "4"],
                       "task_statement": ["Write big reports.", "Lift boxes", "Write big reports.", "Sing, loudly"], "time_share": [.25, .75, 1., 1.]})
stm = pd.DataFrame({"Task": ["Write big reports.", "Sing loudly", "Old lifting text", "Gone"], "Task ID": ["1", "9", "2", "77"]})
mat = pd.DataFrame({"task_20_1": ["Gone"], "task_27_2": ["sing loudly"]})
oews = pd.DataFrame({"O_GROUP": ["total", "detailed", "detailed"], "OCC_CODE": ["00-0000", "11-0001", "11-0002"], "TOT_EMP": ["3", "1,0", "10"], "A_MEAN": ["1", "100", "*"], "H_MEAN": ["1", "1", str(300 / 2080)]})
t = pd.DataFrame({"records": [300, 100], "alone_h_mean": [1., 1.], "with_ai_h_mean": [.1, .5], "alone_h_median": [1., 1.], "with_ai_h_median": [.1, 0.], "success": [.5, 1.]}, index=["write big reports.", "sing loudly"])
ok = {}
L = link(["write big reports.", "sing loudly", "old lifting text", "gone", "absent"], stm, shares, mat).groupby("task").agg(rule=("rule", "first"), n=("row", "size"))
ok["linking rules 1 to 5"] = list(L.loc[["write big reports.", "sing loudly", "old lifting text", "gone", "absent"], "rule"].str[0]) == list("12345") and L.n["write big reports."] == 2
bill = chain.wage_bill(oews); w = chain.occupation_weights(shares.onetsoc_code, bill)
ok["wage bill shares sum to one, equal split"] = np.isclose(w.sum(), 1) and np.isclose(w["11-0002.00"], w["11-0002.01"]) and np.isclose(w["11-0001.00"], .25)
r = lambda **k: chain.run(t, shares, stm, mat, oews, **k)[0]
total = np.log(10) * (.25 * .25 + .375)                       # the gain over ten years, by hand
yr = lambda x: 100 * ((1 + x) ** .1 - 1)                      # compounded
hand = yr(total)
ok["the default compounds: ten yearly steps multiply up to the ten-year gain"] = np.isclose(np.prod([1 + r() / 100] * 10), 1 + total) and not np.isclose(r(), 10 * total)
ok["Hulten sum with the 200-record cut"] = np.isclose(r(), hand)
ok["success halves the only gain"] = np.isclose(r(success=True), yr(total / 2))
ok["zero median takes the mean"] = np.isclose(r(min_records=0), yr(total + np.log(2) * .375))
ok["zero median, no gain"] = np.isclose(r(min_records=0, zero="none"), hand)
ces = lambda s: yr(.25 * np.log((.25 * 10 ** ((s - 1) / s) + .75)) * s / (s - 1) + .375 * np.log(10))
ok["CES at 0.5 and 1.5"] = np.isclose(r(sigma=.5), ces(.5)) and np.isclose(r(sigma=1.5), ces(1.5))
ok["CES tends to Hulten at 1"] = np.isclose(r(sigma=1.00001), hand, rtol=1e-4)
ok["annual rate: a doubling is 7.177 percent a year compounded, 10 divided"] = np.isclose(chain.per_year(1.0), 7.17735, atol=1e-5) and np.isclose(chain.per_year(1.0, "divide"), 10)
ok["the other choice, division by ten, still runs"] = np.isclose(r(annual="divide"), 10 * total)
from usage import half_success_hours, speedup_line
h = pd.DataFrame({"records": [100] * 3, "alone_h_mean": [0., 5., 10.], "success": [1., .5, np.nan]})       # third task: no "yes" record, so 0
ok["a task with no success record counts as 0"] = np.isclose(half_success_hours(h), 5) and np.isclose(half_success_hours(h.assign(alone_h_mean=[0., 5., 20.])), 25 / 3)
v = pd.DataFrame({"school": [10., 12., 14., 13.], "alone_h_median": [2., 4., 8., 1.], "with_ai_h_median": [1., 1., 1., 0.]})
ok["log fit leaves out a zero median"] = np.allclose(speedup_line(v)[0], [4, 16]) and speedup_line(v)[1] == 3
out = pathlib.Path(__file__).parent / "RESULT.txt"
out.write_text("".join(f"{'passed' if v else 'failed'}\t{k}\n" for k, v in ok.items()))
print(out.read_text()); sys.exit(not all(ok.values()))
