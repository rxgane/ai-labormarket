"""
Pilot test of Predictions 1-2 (Section 5 of the paper).
P1: AI usage tilts toward automation (delegation) modes as the checking
    ratio rho falls. P2: conditional on rho, wages add nothing.
Adoption data: Anthropic Economic Index task-level usage and collaboration
modes (automation = directive + feedback_loop; augmentation = task_iteration
+ validation + learning). rho: author-coded verify-vs-do minutes for a
stratified sample of 60 high-usage O*NET tasks (data/pilot_rho_scores.csv),
scored blind to the outcome. Stakes: O*NET 'Consequence of Error'.
"""
import pandas as pd, numpy as np
import statsmodels.api as sm
from scipy.stats import spearmanr, pearsonr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sample = pd.read_csv("data/pilot_sample_60.csv")
rho = pd.read_csv("data/pilot_rho_scores.csv")
df = sample.merge(rho, on="task_name", how="inner")
assert len(df) == 60, f"merge lost rows: {len(df)}"
df["rho"] = df["s_min"] / df["t_min"]
df["log_wage"] = np.log(df["wage"])

print(f"N = {len(df)} tasks; rho: min {df.rho.min():.2f}, median {df.rho.median():.2f}, max {df.rho.max():.2f}")
sp_r, sp_p = spearmanr(df.rho, df.auto_share)
pe_r, pe_p = pearsonr(df.rho, df.auto_share)
print(f"rho vs automation share: Spearman {sp_r:.3f} (p={sp_p:.4f}), Pearson {pe_r:.3f} (p={pe_p:.4f})")
sw_r, sw_p = spearmanr(df.log_wage, df.auto_share)
print(f"wage vs automation share: Spearman {sw_r:.3f} (p={sw_p:.4f})")

for spec, X in {
    "(1) rho only":        df[["rho"]],
    "(2) rho + log wage":  df[["rho", "log_wage"]],
    "(3) + stakes + zone": df[["rho", "log_wage", "coe", "jobzone"]].dropna(),
}.items():
    y = df.loc[X.index, "auto_share"]
    m = sm.OLS(y, sm.add_constant(X)).fit(cov_type="HC1")
    print(f"\n--- {spec} (N={int(m.nobs)}, R2={m.rsquared:.3f}) ---")
    for k in m.params.index:
        if k != "const":
            print(f"  {k:<10} b = {m.params[k]:+.3f}  (se {m.bse[k]:.3f}, p {m.pvalues[k]:.4f})")

fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=200)
ax.scatter(df.rho, df.auto_share, s=28, color="#0F6E56", alpha=0.75)
b = np.polyfit(df.rho, df.auto_share, 1)
xs = np.linspace(0, df.rho.max(), 50)
ax.plot(xs, np.polyval(b, xs), color="#D85A30", lw=1.5)
ax.set_xlabel("checking ratio rho = verify time / do time (author-coded)")
ax.set_ylabel("automation share of AI usage (AEI)")
ax.set_title("Tasks that are harder to check are used collaboratively, not delegated", fontsize=10, loc="left")
for s in ["top", "right"]: ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig("paper/figure2_pilot.png", bbox_inches="tight", facecolor="white")
print("\nsaved paper/figure2_pilot.png")
df.to_csv("data/pilot_merged.csv", index=False)
