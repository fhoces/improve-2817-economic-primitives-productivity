"""Link the task names of the usage files (O*NET 20.1 statements, lower case) to rows of the time-share file (O*NET 29.3).

Rules, in order; each usage task takes the first rule that finds at least one row:
  1 text        same statement, case and spacing ignored, in any occupation
  2 punctuation same statement once punctuation is removed as well
  3 task_id     the statement's Task ID in the O*NET 20.1 file, found again in the 29.3 file
  4 crosswalk   the statement the publisher's own 20.1 to 27.2 crosswalk (task_matches.csv) gives, found in the 29.3 file by rule 1 or 2
"""
import re
import pandas as pd

SPECIAL = {"none", "not_classified"}


def norm(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())


def bare(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", norm(s))).strip()


def link(tasks, statements_201, shares, matches):
    """tasks: iterable of usage task names. Returns a frame task, rule, row (index into shares)."""
    by_norm = shares.groupby(shares.task_statement.map(norm)).groups
    by_bare = shares.groupby(shares.task_statement.map(bare)).groups
    by_id = shares.groupby(shares.task_id.astype(str)).groups
    ids = statements_201.groupby(statements_201["Task"].map(bare))["Task ID"].agg(lambda s: sorted({str(x) for x in s})).to_dict()
    m = matches.dropna(subset=["task_27_2"])
    xw = m.groupby(m.task_20_1.map(bare)).task_27_2.agg(lambda s: sorted(set(s))).to_dict()
    out = []
    for t in tasks:
        if t in SPECIAL:
            continue
        rows, rule = by_norm.get(norm(t)), "1 text"
        if rows is None:
            rows, rule = by_bare.get(bare(t)), "2 punctuation"
        if rows is None:
            rows, rule = sorted({r for i in ids.get(bare(t), []) for r in by_id.get(i, [])}) or None, "3 task_id"
        if rows is None:
            rows = sorted({r for x in xw.get(bare(t), []) for r in (by_bare.get(bare(x)) if by_bare.get(bare(x)) is not None else [])}) or None
            rule = "4 crosswalk"
        if rows is None:
            out.append((t, "5 not linked", -1))
        else:
            out += [(t, rule, r) for r in rows]
    return pd.DataFrame(out, columns=["task", "rule", "row"])
