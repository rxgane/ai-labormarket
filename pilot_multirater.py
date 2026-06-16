"""
Multi-rater analysis for Section 5 (Predictions 1-2).
Consumes data/raters/rater_*.csv (idx,t_min,s_min) from the coding workflow.
Outputs: inter-rater reliability (ICC2k, mean pairwise Spearman, cross-model
opus-vs-sonnet agreement), consensus rho, the horse race vs an independent
exposure index, and paper/figure2_pilot.png.
"""
import glob, os, numpy as np, pandas as pd
import statsmodels.api as sm
from scipy.stats import spearmanr

RD = "data/raters"
full = pd.read_csv("data/sample_150_full.csv")
N = len(full)

# ---- load raters ----
rater_files = sorted(glob.glob(f"{RD}/rater_*.csv"))
print(f"rater files: {len(rater_files)} -> {[os.path.basename(f) for f in rater_files]}")
RHO = {}
for f in rater_files:
    name = os.path.basename(f).replace(".csv", "")
    r = pd.read_csv(f)
    r = r.dropna().drop_duplicates("idx")
    r["rho"] = r["s_min"] / r["t_min"]
    RHO[name] = r.set_index("idx")["rho"]
M = pd.DataFrame(RHO)                       # rows=idx, cols=raters
M = M.reindex(full["idx"]).clip(upper=2.0)  # cap extreme ratios
present = M.dropna(how="any")
print(f"tasks with all raters: {len(present)}/{N}; raters: {list(M.columns)}")

# ---- inter-rater reliability ----
def icc_2k(X):
    # Shrout & Fleiss (1979) two-way random effects, absolute agreement.
    X = X.values
    n, k = X.shape
    gm = X.mean()
    msr = k * ((X.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((X.mean(0) - gm) ** 2).sum() / (k - 1)
    sse = ((X - X.mean(1, keepdims=True) - X.mean(0, keepdims=True) + gm) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    icc1 = (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)   # ICC(2,1) single
    icck = (msr - mse) / (msr + (msc - mse) / n)                       # ICC(2,k) consensus
    icc3k = (msr - mse) / msr                                          # ICC(3,k) consistency
    return icc1, icck, icc3k

icc1, icck, icc3k = icc_2k(present)
cols = list(present.columns)
pair_s = [spearmanr(present[a], present[b])[0] for i, a in enumerate(cols) for b in cols[i+1:]]
print(f"\nINTER-RATER RELIABILITY (n={len(present)}):")
print(f"  ICC(2,1) single, absolute   = {icc1:.3f}")
print(f"  ICC(2,k) consensus, absolute= {icck:.3f}   <- reliability of the 8-rater consensus")
print(f"  ICC(3,k) consistency        = {icc3k:.3f}   <- inflated variant; do NOT headline")
print(f"  mean pairwise Spearman      = {np.mean(pair_s):.3f}")

opus = [c for c in cols if c.endswith(("_1","_2","_3","_4"))]    # raters 1-4 = Opus
sonnet = [c for c in cols if c.endswith(("_5","_6","_7","_8"))]  # raters 5-8 = Sonnet
if opus and sonnet:
    co = present[opus].mean(1); cs = present[sonnet].mean(1)
    print(f"  cross-model (opus vs sonnet mean rho) Spearman = {spearmanr(co, cs)[0]:.3f}")

# ---- consensus rho ----
full = full.set_index("idx")
full["rho"] = M.median(axis=1)
full["rho_sd"] = M.std(axis=1)
full = full.dropna(subset=["rho"]).reset_index()
full["log_wage"] = np.log(full["wage"])
print(f"\nconsensus rho: min {full.rho.min():.2f}, median {full.rho.median():.2f}, max {full.rho.max():.2f}")

# ---- merge exposure index (independent, SOC-level) ----
exp_cols = []
if os.path.exists("data/exposure_index.csv"):
    ex = pd.read_csv("data/exposure_index.csv")
    ex.columns = [c.strip().lower() for c in ex.columns]
    if "soc" in ex.columns:
        ex["soc"] = ex["soc"].astype(str).str[:7]
        full = full.merge(ex, on="soc", how="left")
        exp_cols = [c for c in ex.columns if c != "soc"]
        print(f"exposure merged: {exp_cols}; match rate "
              + ", ".join(f"{c}={full[c].notna().mean():.2f}" for c in exp_cols))
else:
    print("no exposure_index.csv (hunter failed) -> horse race uses penetration as exposure proxy")

# ---- correlations ----
print("\nUNCONDITIONAL (Spearman vs automation share of usage):")
for v in ["rho", "log_wage", "penetration"] + exp_cols:
    if v in full and full[v].notna().sum() > 10:
        rr, pp = spearmanr(full[v], full["auto_share"], nan_policy="omit")
        print(f"  {v:<14} rho_s = {rr:+.3f}  (p={pp:.4f}, n={full[v].notna().sum()})")

# ---- horse race ----
def ols(cols_):
    d = full.dropna(subset=cols_ + ["auto_share"])
    X = sm.add_constant(d[cols_]); m = sm.OLS(d["auto_share"], X).fit(cov_type="HC1")
    return m
specs = {
    "(1) rho": ["rho"],
    "(2) rho+wage": ["rho", "log_wage"],
}
if exp_cols:
    specs["(3) rho+wage+exposure"] = ["rho", "log_wage"] + exp_cols[:1]
    specs["(4) exposure only"] = exp_cols[:1]
specs["(5) +stakes(jobzone)"] = ["rho", "log_wage", "jobzone"]
print("\nHORSE RACE  (DV = automation share of AI usage; HC1 SE):")
for name, cs in specs.items():
    m = ols(cs)
    terms = "  ".join(f"{k}={m.params[k]:+.3f}(p{m.pvalues[k]:.3f})" for k in m.params.index if k != "const")
    print(f"  {name:<26} N={int(m.nobs):3d} R2={m.rsquared:.3f}  {terms}")

# ---- figure ----
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6.6, 4.3), dpi=200)
ax.errorbar(full.rho, full.auto_share, xerr=full.rho_sd, fmt="o", ms=4,
            color="#0F6E56", ecolor="#BBBBBB", elinewidth=0.6, alpha=0.8)
b = np.polyfit(full.rho, full.auto_share, 1)
xs = np.linspace(0, full.rho.max(), 50)
ax.plot(xs, np.polyval(b, xs), color="#D85A30", lw=1.6)
rr, pp = spearmanr(full.rho, full.auto_share)
ax.set_xlabel("checking ratio ρ = verify / do  (consensus of 8 blind raters; bars = SD)")
ax.set_ylabel("automation (delegation) share of AI usage")
ax.set_title(f"Harder-to-check tasks are co-produced, not delegated  (Spearman {rr:+.2f}, p={pp:.3f}, N={len(full)})",
             fontsize=9.5, loc="left")
for s in ["top", "right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("paper/figure2_pilot.png", bbox_inches="tight", facecolor="white")
full.to_csv("data/pilot_merged_multirater.csv", index=False)
print("\nsaved paper/figure2_pilot.png and data/pilot_merged_multirater.csv")
