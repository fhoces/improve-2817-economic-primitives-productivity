"""Checks of the usage files and of the open choice mean/median. Computes no productivity number."""
import sys, pathlib
import numpy as np
from usage import FILES, half_success_hours, load, speedup_line, task_table

R = pathlib.Path(sys.argv[1])
for name, f in FILES.items():
    g = load(R / f)
    t = task_table(g)
    v = lambda facet, var, c=None: g[(g.facet == facet) & (g.variable == var) & ((g.cluster_name == c) if c else True)].value.iloc[0]
    print(f"== {name}")
    print(f"top ten tasks {t.pct.nlargest(10).sum():.2f}%  success {v('task_success', 'task_success_pct', 'yes'):.2f}%  "
          f"alone {v('human_only_time', 'human_only_time_mean'):.3f} h  with AI {v('human_with_ai_time', 'human_with_ai_time_mean'):.2f} min")
    k = t[t.records >= 100]
    print("tasks with 100+", len(k), "missing", k.isna().sum()[lambda s: s > 0].to_dict())
    for stat in ("mean", "median"):
        x = k.dropna(subset=["school", "alone_h_" + stat, "with_ai_h_" + stat])
        sp = x["alone_h_" + stat] / x["with_ai_h_" + stat]
        for lab, w in (("unweighted", None), ("weighted by records", np.sqrt(x.records))):
            b, a = np.polyfit(x.school, sp, 1, w=w)
            print(f"speedup from {stat:6s} {lab:20s} at 12y {a + 12 * b:6.2f}  at 16y {a + 16 * b:6.2f}")
        (s12, s16), n = speedup_line(k, stat)
        print(f"speedup from {stat:6s} fit in logs ({n} tasks)  at 12y {s12:6.2f}  at 16y {s16:6.2f}")
        for lab, w in (("unweighted", False), ("weighted by records", True)):
            print(f"success 50% at {stat:6s} {lab:20s} {half_success_hours(k, stat, w):6.2f} h")
    y = k.assign(success=k.success.fillna(0)); b, a = np.polyfit(y.school, 100 * y.success, 1)
    print(f"success at 12y {a + 12 * b:.1f}%  16y {a + 16 * b:.1f}%; under 12 years, mean {100 * y.success[y.school < 12].mean():.1f}%")
