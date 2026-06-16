"""
Calibration v0.1 -- When does a task flip from human to AI?
Model: task flips when r > rho + c/(w*t), where
  r   = reliability (P(output clears the quality bar))
  rho = s/t = verification time / doing time
  c   = compute cost per completed attempt
  w*t = human cost of the task (loaded wage x hours)
AI cost with full human verification + retry:  K1 = (c + w*s) / r

Empirical anchors (June 2026):
  - GDPval (arXiv 2510.04374): expert does avg task in 404 min ($361);
    expert *grading* of one output averages 109 min ($86).
    => economy-average rho ~= 109/404 = 0.27 (time) or 86/361 = 0.24 (cost)
  - GDPval win/tie vs expert: 12% (GPT-4o, ~2024.5) -> 47.6% (Opus 4.1, ~2025.7)
    => logit-linear trend for frontier-task r(t)
  - METR: 50% time horizon ~12h (mid-2026), doubling ~4 months
  - Epoch: inference price at constant capability falling ~10x/yr
  - Wages: ~BLS OES mean hourly x 1.4 loading (approximate, to be replaced
    with real OES pulls in v0.2)
"""

import math

def logit(p): return math.log(p / (1 - p))
def sigma(x): return 1 / (1 + math.exp(-x))

# ---- frontier reliability trend fitted to GDPval win/tie vs expert ----
T0, R0 = 2024.5, 0.12    # GPT-4o
T1, R1 = 2025.7, 0.476   # Claude Opus 4.1
B = (logit(R1) - logit(R0)) / (T1 - T0)   # slope per year on logit scale
NOW = 2026.45                              # mid-June 2026

def r_frontier(t):
    return sigma(logit(R1) + B * (t - T1))

# Task archetypes:
# (name, occupation anchor, loaded $/hr, t hours, s verify hours, c $ today, r today est.)
ROWS = [
    ("Routine support reply",      "customer service rep",  29,  0.15, 0.02,  0.03, 0.95),
    ("First-draft copy/post",      "writer/editor",         56,  3.0,  0.5,   0.50, 0.90),
    ("Junior coding task",         "software developer",    92,  6.0,  1.2,   5.00, 0.80),
    ("Avg GDPval knowledge task",  "blended professional",  54,  6.73, 1.82,  4.00, None),  # r from trend
    ("Contract first-pass review", "lawyer",               118,  4.0,  1.5,   3.00, 0.70),
    ("Expert analysis memo",       "analyst/consultant",    77,  8.0,  4.0,  15.00, 0.55),
    ("Novel judgment/research",    "senior expert",        120, 12.0, 10.0,  40.00, 0.35),
]

def flip_year(r_now, r_star):
    """Year when this row's reliability crosses r_star, sliding along the
    frontier slope B from its estimated level today."""
    if r_star >= 1:
        return None
    return NOW + (logit(r_star) - logit(r_now)) / B

print(f"Fitted frontier trend: logit(r) slope = {B:.2f}/yr; "
      f"projected frontier win/tie vs expert mid-2026 = {r_frontier(NOW):.0%}\n")

hdr = (f"{'Task archetype':<28}{'w*t human':>10}{'AI today':>10}{'ratio':>7}"
       f"{'rho':>6}{'r now':>7}{'r*':>6}{'flip':>8}{'max save':>9}")
print(hdr); print("-" * len(hdr))

results = []
for name, occ, w, t, s, c, r_now in ROWS:
    if r_now is None:
        r_now = r_frontier(NOW)
    human = w * t
    rho = s / t
    r_star = rho + c / human          # adoption threshold on r
    ai = (c + w * s) / r_now          # AI + full human verification, retry
    fy = flip_year(r_now, r_star)
    max_save = 1 - rho                # cap on automatable surplus as r->1, c->0
    fy_s = f"{fy:7.1f}" if fy else "  never"
    results.append((name, human, ai, rho, r_now, r_star, fy, max_save))
    print(f"{name:<28}{human:>9.0f}${ai:>9.0f}${human/ai:>6.1f}x"
          f"{rho:>6.2f}{r_now:>7.2f}{r_star:>6.2f}{fy_s:>8}{max_save:>8.0%}")

# ---- sensitivity: verification time +/-2x, trend slope half/double ----
print("\nSensitivity of flip year (avg GDPval task):")
w, t, c = 54, 6.73, 4.00
for s_mult, label in [(0.5, "s x0.5"), (1.0, "s x1.0"), (2.0, "s x2.0")]:
    s = 1.82 * s_mult
    r_star = s / t + c / (w * t)
    for b_mult, blabel in [(0.5, "slow trend"), (1.0, "fitted"), (1.4, "fast trend")]:
        b = B * b_mult
        fy = NOW + (logit(r_star) - logit(r_frontier(NOW))) / b
        print(f"  {label}, {blabel:<11}: rho={s/t:.2f}, flip ~ {fy:.1f}")
