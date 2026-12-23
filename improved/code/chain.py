"""From per-task usage aggregates to the implied labor productivity gain (report, chapter 4 and notes 6 to 9)."""
import numpy as np
import pandas as pd
from link import link

# OEWS May 2024 publishes some O*NET/SOC 2018 codes only as a combined code
OEWS_COMBINED = {"13-1021": "13-1020", "13-1022": "13-1020", "13-1023": "13-1020", "13-2022": "13-2020", "13-2023": "13-2020",
                 "21-1011": "21-1018", "21-1014": "21-1018", "25-2055": "25-2052", "25-2056": "25-2052",
                 "25-9042": "25-9045", "25-9043": "25-9045", "29-2011": "29-2010", "29-2012": "29-2010",
                 "31-1121": "31-1120", "31-1122": "31-1120", "39-7011": "39-7010", "39-7012": "39-7010",
                 "47-4091": "47-4090", "47-4099": "47-4090", "51-2022": "51-2028", "51-2023": "51-2028", "51-2092": "51-2090",
                 "53-1042": "53-1047", "53-1043": "53-1047", "53-1044": "53-1047"}
FULL_YEAR_HOURS = 2080


def wage_bill(oews):
    """Wage bill of each detailed occupation, and the national total (sum over all detailed occupations)."""
    d = oews[oews.O_GROUP == "detailed"]
    num = lambda s: pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce")
    annual = num(d.A_MEAN).fillna(num(d.H_MEAN) * FULL_YEAR_HOURS)
    bill = pd.Series((num(d.TOT_EMP) * annual).values, index=d.OCC_CODE.values)
    assert not bill.isna().any() and bill.index.is_unique
    return bill


def occupation_weights(codes, bill):
    """Share of the national wage bill for each O*NET code; a code shared by several O*NET codes is split equally."""
    c = pd.DataFrame({"code": sorted(set(codes))})
    c["soc"] = c.code.str[:7].map(lambda s: s if s in bill.index else OEWS_COMBINED.get(s))
    c["n"] = c.groupby("soc").code.transform("size")
    c["w"] = c.soc.map(bill) / c.n / bill.sum()
    return c.set_index("code").w.fillna(0.0)      # no OEWS employment: no weight


def task_gain(t, stat="median", zero="mean"):
    """ln(time alone) - ln(time with AI). zero: what to do when the median time with AI is 0 ('mean' or 'none')."""
    r = t["alone_h_" + stat] / t["with_ai_h_" + stat]
    bad = ~np.isfinite(r) | (r <= 0)
    if zero == "mean":
        r = r.where(~bad, t.alone_h_mean / t.with_ai_h_mean)
    else:
        r = r.where(~bad, 1.0)
    return np.log(r)


def rows_gain(gain, links, n_rows):
    """Gain of each row of the time-share file. Two usage tasks on one row: their record-weighted mean."""
    x = links[links.row >= 0].merge(gain, left_on="task", right_index=True)
    x["g"] = x.gain * x.records
    s = x.groupby("row")[["g", "records"]].sum()
    out = np.zeros(n_rows)
    out[s.index] = s.g / s.records
    return out


def per_year(total, annual="compound", years=10):
    """Yearly rate in percent from the gain over all the years (a fraction). 'compound': the constant yearly growth that adds up to the
    gain, (1 + total)^(1/years) - 1. 'divide': total / years, the default of this code until 23 December 2026."""
    if annual not in ("compound", "divide"):
        raise ValueError(annual)
    return 100 * ((1 + total) ** (1 / years) - 1 if annual == "compound" else total / years)


def aggregate(shares, g, occ_w, sigma=1.0, annual="compound"):
    """Percentage points a year, and the ten-year gain by occupation. sigma = 1 is Hulten on tasks; otherwise a CES index inside each occupation first."""
    share = shares.time_share / shares.groupby("onetsoc_code").time_share.transform("sum")
    if abs(sigma - 1) < 1e-9:
        occ = (share * g).groupby(shares.onetsoc_code).sum()
    else:
        rho = (sigma - 1) / sigma
        occ = np.log((share * np.exp(rho * g)).groupby(shares.onetsoc_code).sum()) / rho
    contrib = occ * occ_w.reindex(occ.index).fillna(0)
    return per_year(contrib.sum(), annual), contrib


def run(t, shares, statements, matches, oews, min_records=200, stat="median", zero="mean", rules=4, success=False, sigma=1.0, time_weights=True, annual="compound"):
    k = t[t.records >= min_records]
    gain = task_gain(k, stat, zero)
    if success:
        gain = gain * k.success.fillna(0)
    links = link(k.index, statements, shares, matches)
    links = links[links.rule.str[0].astype(int) <= rules]
    if not time_weights:
        shares = shares.assign(time_share=1.0)
    g = rows_gain(pd.DataFrame({"gain": gain, "records": k.records}), links, len(shares))
    return aggregate(shares, g, occupation_weights(shares.onetsoc_code, wage_bill(oews)), sigma, annual)
