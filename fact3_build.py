"""
Fact 3 figure: young-to-prime employment ratio, high- vs low-AI-exposure occupations.
Documented, reproducible build (matches the methods appendix in checking_ratio.tex, app:fact3).

Data:
  data/cps/monthly/cps_YY_MON.csv  -- 59 CPS Basic Monthly aggregates (2021-2025, Oct-2025 absent),
       columns: year, month, occ_detailed (2018 Census occ code), age_band {young,prime,other},
       employed_weighted (sum of PWCMPWGT/10000 over employed persons), n_unweighted.
       Young = ages 22-27; prime = ages 35-54 (set in the upstream monthly build).
  data/census_soc_xwalk.xlsx, sheet '2018 Census Occ Code List' -- 2018 Census code -> 2018 SOC code.
  data/exposure_index.csv -- Felten-Raj-Seamans AIOE keyed by 7-char SOC (column 'aioe').

Method:
  1. Concatenate the 59 monthly files.
  2. Map each occupation (occ_detailed) to AIOE: Census code -> SOC (crosswalk) -> AIOE (exposure_index);
     where a Census code maps to several SOC codes, use the mean AIOE across them.
  3. Split occupations at the median AIOE of the matched occupations (occupation-level, unweighted):
     high-exposure = AIOE above the median, low-exposure = at/below.
  4. For each (year, month, group) sum employed_weighted for young and prime; ratio R = young/prime.
  5. Normalize each group's R to its 2021 calendar-year mean (= 100).
  6. Plot the two monthly series 2021-2025 (Oct-2025 gap). Save paper/fact3_cps.png.
"""
import glob, re
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

MON = {m: i+1 for i, m in enumerate(
    ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'])}

# 1. load panel
rows = []
for f in sorted(glob.glob("data/cps/monthly/cps_*.csv")):
    m = re.search(r"cps_(\d{2})_([a-z]{3})\.csv", f)
    yr, mo = 2000 + int(m.group(1)), MON[m.group(2)]
    d = pd.read_csv(f)
    d["year"], d["month"] = yr, mo
    rows.append(d)
panel = pd.concat(rows, ignore_index=True)

# 2. occupation -> AIOE
xw = pd.read_excel("data/census_soc_xwalk.xlsx", sheet_name="2018 Census Occ Code List", header=4)
xw = xw.rename(columns={c: c.strip() for c in xw.columns})
xw = xw[["2018 Census Code", "2018 SOC Code"]].copy()
xw["census"] = pd.to_numeric(xw["2018 Census Code"], errors="coerce")
xw = xw.dropna(subset=["census"]).copy()
xw["census"] = xw["census"].astype(int)
xw["soc7"] = xw["2018 SOC Code"].astype(str).str.strip().str[:7]

exp = pd.read_csv("data/exposure_index.csv")
exp["soc7"] = exp["soc"].astype(str).str.strip().str[:7]
xw = xw.merge(exp[["soc7", "aioe"]], on="soc7", how="left")
# Census code -> mean AIOE across mapped SOC codes
occ_aioe = xw.groupby("census")["aioe"].mean().reset_index().rename(columns={"census": "occ_detailed"})

panel = panel.merge(occ_aioe, on="occ_detailed", how="left")
matched = panel.dropna(subset=["aioe"])

# 3. median split over matched distinct occupations (occupation-level, unweighted)
occ_level = matched.drop_duplicates("occ_detailed")[["occ_detailed", "aioe"]]
med = occ_level["aioe"].median()
matched = matched.copy()
matched["group"] = np.where(matched["aioe"] > med, "high", "low")
n_hi = (occ_level["aioe"] > med).sum(); n_lo = (occ_level["aioe"] <= med).sum()
cov = matched["occ_detailed"].nunique() / panel["occ_detailed"].nunique()

# 4. young/prime ratio per group-month
g = (matched[matched.age_band.isin(["young", "prime"])]
     .groupby(["year", "month", "group", "age_band"])["employed_weighted"].sum().reset_index())
w = g.pivot_table(index=["year", "month", "group"], columns="age_band",
                  values="employed_weighted").reset_index()
w["R"] = w["young"] / w["prime"]
w["t"] = w["year"] + (w["month"] - 1) / 12

# 5. normalize each group to its 2021 calendar-year mean
out = {}
for grp in ["high", "low"]:
    s = w[w.group == grp].sort_values("t").copy()
    base = s.loc[s.year == 2021, "R"].mean()
    s["idx"] = 100 * s["R"] / base
    out[grp] = s

# 12-month centered moving average (the monthly ratio is volatile; the trend is the content)
for grp in ["high", "low"]:
    out[grp]["ma"] = out[grp]["idx"].rolling(12, center=True, min_periods=6).mean()

# diagnostics
print(f"median AIOE (split) = {med:.4f}; occupations: high={n_hi}, low={n_lo}; coverage={cov:.0%}")
for grp in ["high", "low"]:
    s = out[grp]
    v25 = s.loc[s.year == 2025, "idx"].mean()
    print(f"  {grp}: 2025 annual-mean index = {v25:.1f}")

# 6. plot: faint raw monthly + bold 12-month moving average
COL = {"high": "#A32D2D", "low": "#185FA5"}
LAB = {"high": "high AI-exposure occupations", "low": "low AI-exposure occupations"}
fig, ax = plt.subplots(figsize=(7.0, 4.3), dpi=200)
for grp in ["high", "low"]:
    s = out[grp]
    ax.plot(s.t, s.idx, color=COL[grp], lw=0.8, alpha=0.22)
    ax.plot(s.t, s.ma, color=COL[grp], lw=2.4, label=LAB[grp])
ax.axhline(100, color="#999", lw=0.8, ls=":")
ax.set_xlabel("year"); ax.set_ylabel("young/prime employment ratio (2021 mean = 100)")
ax.set_title("Fact 3: young-to-prime employment by AI exposure (CPS)", fontsize=10, loc="left")
ax.legend(fontsize=8, frameon=False)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig("paper/fact3_cps.png", bbox_inches="tight", facecolor="white")
print("saved paper/fact3_cps.png (faint raw monthly + bold 12-mo moving average)")
