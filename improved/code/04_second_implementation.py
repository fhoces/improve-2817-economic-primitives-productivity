"""The default numbers again, written a second time with the csv module and plain loops, sharing no code with chain.py or link.py."""
import csv, math, re, sys, pathlib
from collections import defaultdict
R = pathlib.Path(sys.argv[1]); csv.field_size_limit(10**9)
key = lambda s: " ".join(re.sub(r"[^a-z0-9]", " ", s.lower()).split())
rd = lambda p: csv.DictReader(open(p, encoding="utf-8-sig", newline=""))
rows = [(r["onetsoc_code"], r["task_id"], r["task_statement"], float(r["time_share"])) for r in rd(R / "timeshare/robot_exposure_tasks.csv")]
raw, txt, tid, tot = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(float)
for i, (o, j, s, h) in enumerate(rows):
    raw[" ".join(s.lower().split())].append(i); txt[key(s)].append(i); tid[j].append(i); tot[o] += h
ids, xw = defaultdict(set), defaultdict(set)
for r in rd(R / "onet/onet_task_statements_20_1.csv"): ids[key(r["Task"])].add(r["Task ID"])
for r in rd(R / "onet/task_matches.csv"):
    if r["task_27_2"]: xw[key(r["task_20_1"])].add(key(r["task_27_2"]))
bill = {}
for r in rd(R / "oews/national_M2024_dl.csv"):
    if r["O_GROUP"] == "detailed":
        a = r["A_MEAN"].replace(",", ""); bill[r["OCC_CODE"]] = float(r["TOT_EMP"].replace(",", "")) * (float(a) if a[0].isdigit() else 2080 * float(r["H_MEAN"]))
def soc(o):
    c = o[:7]
    if c in bill: return c
    group = {"13-102": "13-1020", "13-202": "13-2020", "21-101": "21-1018", "25-205": "25-2052", "25-904": "25-9045", "29-201": "29-2010", "31-112": "31-1120",
             "39-701": "39-7010", "47-409": "47-4090", "51-202": "51-2028", "51-209": "51-2090", "53-104": "53-1047"}
    return group.get(c[:6])
n = defaultdict(int)
for o in tot: n[soc(o)] += 1
W = sum(bill.values())
for name, f in (("Claude.ai", "aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv"), ("API", "aei/aei_raw_1p_api_2025-11-13_to_2025-11-20.csv")):
    v = defaultdict(dict)
    for r in rd(R / f):
        if r["geography"] == "global" and r["facet"] in ("onet_task", "onet_task::human_only_time", "onet_task::human_with_ai_time", "onet_task::task_success"):
            v[r["variable"]][r["cluster_name"]] = float(r["value"])
    num, den, numS = defaultdict(float), defaultdict(float), defaultdict(float)
    for t, c in v["onet_task_count"].items():
        if c < 200 or t in ("none", "not_classified"): continue
        a, b = v["onet_task_human_only_time_median"][t], v["onet_task_human_with_ai_time_median"][t]
        if a <= 0 or b <= 0: a, b = v["onet_task_human_only_time_mean"][t], v["onet_task_human_with_ai_time_mean"][t]
        g = math.log(60 * a / b); s = v["onet_task_task_success_pct"].get(t + "::yes", 0) / 100
        k = key(t); hit = raw.get(" ".join(t.lower().split())) or txt.get(k) or sorted({i for j in ids[k] for i in tid.get(j, [])}) or sorted({i for x in xw[k] for i in txt.get(x, [])})
        for i in hit: num[i] += g * c; numS[i] += g * s * c; den[i] += c
    ten = lambda q: sum(q[i] / den[i] * rows[i][3] / tot[rows[i][0]] * bill.get(soc(rows[i][0]), 0) / n[soc(rows[i][0])] / W for i in den)
    f2 = lambda q: 100 * (math.exp(math.log(1 + ten(q)) / 10) - 1)        # ten equal yearly steps that multiply up to 1 + the ten-year gain
    print(f"{name}: baseline {f2(num):.4f}, success adjusted {f2(numS):.4f}")
