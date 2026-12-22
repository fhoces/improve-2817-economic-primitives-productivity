"""Read one usage file of the January 2026 release into a table with one row per O*NET task (global rows only)."""
import numpy as np
import pandas as pd

FILES = {"Claude.ai": "aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv",
         "API": "aei/aei_raw_1p_api_2025-11-13_to_2025-11-20.csv"}
SPECIAL = {"none", "not_classified"}


def load(path):
    cols = ["geography", "facet", "level", "variable", "cluster_name", "value"]
    d = pd.read_csv(path, usecols=cols, low_memory=False)
    return d[d.geography == "global"]


def task_table(g):
    def pick(facet, variable):
        x = g[(g.facet == facet) & (g.variable == variable)]
        assert not x.cluster_name.duplicated().any(), (facet, variable)
        return x.set_index("cluster_name").value
    t = pd.DataFrame({"records": pick("onet_task", "onet_task_count"), "pct": pick("onet_task", "onet_task_pct")})
    for stat in ("mean", "median"):
        t["alone_h_" + stat] = pick("onet_task::human_only_time", f"onet_task_human_only_time_{stat}")
        t["with_ai_h_" + stat] = pick("onet_task::human_with_ai_time", f"onet_task_human_with_ai_time_{stat}") / 60
    t["school"] = pick("onet_task::human_education_years", "onet_task_human_education_years_mean")
    for var, name in (("pct", "success"), ("count", "n_yes")):
        s = pick("onet_task::task_success", f"onet_task_task_success_{var}")
        yes = s[s.index.str.endswith("::yes")]
        yes.index = yes.index.str[: -len("::yes")]
        t[name] = yes
    s = pick("onet_task::task_success", "onet_task_task_success_count")
    no = s[s.index.str.endswith("::no")]; no.index = no.index.str[: -len("::no")]
    t["n_no"] = no
    t["success"] /= 100
    return t[~t.index.isin(SPECIAL)]


def half_success_hours(k, stat="mean", weighted=False):
    """Hours at which the straight line of success on time alone crosses 50 percent.
    A task with no "yes" record at all has no success row in the file: its success is 0, it is not left out (Figure 4.3 counts it)."""
    b, a = np.polyfit(k["alone_h_" + stat], 100 * k.success.fillna(0), 1, w=np.sqrt(k.records) if weighted else None)
    return (50 - a) / b


def speedup_line(k, stat="median", years=(12, 16)):
    """Speedup at given years of schooling, from a straight line through the logs (Figure 4.1 has a log axis). Undefined logs are left out."""
    s = k["alone_h_" + stat] / k["with_ai_h_" + stat]
    s = s[np.isfinite(s) & (s > 0)]
    return np.exp(np.polyval(np.polyfit(k.school[s.index], np.log(s), 1), years)), len(s)
