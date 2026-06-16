"""
v0.2 -- AI spending vs payroll from public databases, June 2026.
Inputs in data/ (see sources.md): FRED (COE, PAYEMS, USPRIV), BLS OES API
(May 2025 mean hourly wages), Census BTOS (AI use), OWID/Stanford AI Index
(corporate AI investment). Survey constants cited inline.
"""
import csv, json

def fred_latest(path):
    with open(path) as f:
        rows = list(csv.reader(f))
    return rows[-1][0], float(rows[-1][1])

d_coe, coe = fred_latest("data/fred_coe.csv")          # $B, SAAR
d_pay, payems = fred_latest("data/fred_payems.csv")    # thousands
d_prv, uspriv = fred_latest("data/fred_uspriv.csv")    # thousands

comp_per_emp = coe * 1e9 / (payems * 1e3)

# --- AI spending estimates (documented constants) ---
CFO_2025, CFO_2026 = 1358, 2068        # $/employee/yr, Atlanta Fed CFO Survey, May 2026
RAMP_MED, RAMP_T10, RAMP_T1 = 11.38, 611, 7449   # $/employee/MONTH, Ramp Econ Lab
OWID_2024, OWID_2025 = 218.56, 489.59  # $B global corporate AI investment (data/owid_ai_investment.csv)
BTOS_USE = 20.6                        # % of firms using AI, cycle 202611 (data/btos_national.xlsx)

agg_2026 = CFO_2026 * uspriv * 1e3 / 1e9   # $B, expected 2026 AI spend, private employment basis

print(f"Compensation of employees (FRED COE, {d_coe}):   ${coe/1000:,.2f}T SAAR")
print(f"Total nonfarm employment ({d_pay}):              {payems/1000:,.1f}M")
print(f"Private employment ({d_prv}):                    {uspriv/1000:,.1f}M")
print(f"Average comp per employee (COE/PAYEMS):          ${comp_per_emp:,.0f}/yr")
print(f"Census BTOS firms currently using AI:            {BTOS_USE}%")
print(f"Global corporate AI investment (AI Index/OWID):  ${OWID_2024:.0f}B (2024) -> ${OWID_2025:.0f}B (2025)")
print()
print(f"Expected 2026 US business AI spend (CFO survey x private emp): ${agg_2026:,.0f}B")
print(f"  -> share of total compensation of employees:   {agg_2026/coe:.2%}")
print(f"  -> per-employee: ${CFO_2026:,} vs comp ${comp_per_emp:,.0f} = {CFO_2026/comp_per_emp:.2%}")
print()
print("Ramp transaction data ($/employee/yr vs avg comp):")
for label, m in [("median firm", RAMP_MED), ("top 10%", RAMP_T10), ("top 1% ('AI-pilled')", RAMP_T1)]:
    yr = m * 12
    print(f"  {label:<22} ${yr:>9,.0f}/yr  = {yr/comp_per_emp:7.2%} of an average worker's comp")

# --- recalibration with real OES May 2025 wages (BLS API pull) ---
print("\n--- Calibration v0.2: BLS OES May 2025 mean hourly x 1.4 loading ---")
import math
def logit(p): return math.log(p/(1-p))
B_SLOPE = (logit(0.476) - logit(0.12)) / 1.2
NOW = 2026.45
def r_frontier(t): return 1/(1+math.exp(-(logit(0.476) + B_SLOPE*(t-2025.7))))

OES = {"customer service rep": 22.40, "writer/author": 41.39, "software developer": 71.20,
       "lawyer": 89.35, "financial analyst": 56.15, "all occupations": 33.54}
LOAD = 1.4
ROWS = [
    ("Routine support reply",      OES["customer service rep"]*LOAD, 0.15, 0.02,  0.03, 0.95),
    ("First-draft copy/post",      OES["writer/author"]*LOAD,        3.0,  0.5,   0.50, 0.90),
    ("Junior coding task",         OES["software developer"]*LOAD,   6.0,  1.2,   5.00, 0.80),
    ("Avg GDPval knowledge task",  54.0,                             6.73, 1.82,  4.00, r_frontier(NOW)),
    ("Contract first-pass review", OES["lawyer"]*LOAD,               4.0,  1.5,   3.00, 0.70),
    ("Expert analysis memo",       OES["financial analyst"]*LOAD,    8.0,  4.0,  15.00, 0.55),
    ("Novel judgment/research",    120.0,                           12.0, 10.0,  40.00, 0.35),
]
print(f"{'Task':<28}{'w ($/hr)':>9}{'human':>8}{'AI now':>8}{'ratio':>7}{'flip':>8}")
for name, w, t, s, c, r in ROWS:
    human, ai = w*t, (c + w*s)/r
    r_star = s/t + c/(w*t)
    fy = NOW + (logit(r_star) - logit(r))/B_SLOPE if r_star < 1 else None
    print(f"{name:<28}{w:>9.1f}{human:>7.0f}${ai:>7.0f}${human/ai:>6.1f}x{fy:>8.1f}")
