"""Complete the CPS occupation x industry panel: download + parse any missing months
(2021-2025, excluding Oct 2025 which was not collected). Inline, no agents."""
import os, csv, io, urllib.request, glob

D = "/Users/ramganeshan/Documents/ai-labor-breakeven/data/cps_ind"
UA = "WilliamMary-Research ramganeshan@wm.edu"
MONTHS = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']
YEARS = [2021, 2022, 2023, 2024, 2025]

have = set(os.path.basename(f) for f in glob.glob(f"{D}/cps_*.csv"))
expected = [(y, mo) for y in YEARS for mo in MONTHS if not (y == 2025 and mo == 'oct')]
missing = [(y, mo) for (y, mo) in expected if f"cps_{str(y)[2:]}_{mo}.csv" not in have]
print(f"have {len(have)} files; missing {len(missing)}: {[f'{mo}{str(y)[2:]}' for y,mo in missing]}", flush=True)

def idx(header, name):
    low = [h.strip().lower() for h in header]
    return low.index(name)

for y, mo in missing:
    yy = str(y)[2:]
    url = f"https://www2.census.gov/programs-surveys/cps/datasets/{y}/basic/{mo}{yy}pub.csv"
    raw = f"{D}/{mo}{yy}_raw.csv"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(raw, "wb") as out:
            out.write(r.read())
    except Exception as e:
        print(f"  {mo}{yy}: download FAILED ({e})", flush=True); continue
    if os.path.getsize(raw) < 1_000_000:
        print(f"  {mo}{yy}: too small / missing file, skip", flush=True); os.remove(raw); continue
    cells = {}  # (occ, ind, band) -> [wsum, n]
    tot = 0.0
    with open(raw, newline="") as f:
        rd = csv.reader(f); hdr = next(rd)
        ia, ie, iw, io_, ii = (idx(hdr,"prtage"), idx(hdr,"pemlr"), idx(hdr,"pwcmpwgt"),
                               idx(hdr,"ptio1ocd"), idx(hdr,"prmjind1"))
        for row in rd:
            try:
                if int(row[ie]) not in (1, 2): continue          # employed
                occ = int(row[io_]);  ind = int(row[ii]); age = int(row[ia])
                w = float(row[iw]) / 10000.0
            except (ValueError, IndexError): continue
            if occ <= 0 or w <= 0: continue
            band = "young" if 22 <= age <= 27 else "prime" if 35 <= age <= 54 else "other"
            k = (occ, ind, band); c = cells.setdefault(k, [0.0, 0]); c[0] += w; c[1] += 1; tot += w
    os.remove(raw)
    with open(f"{D}/cps_{yy}_{mo}.csv", "w", newline="") as f:
        wtr = csv.writer(f); wtr.writerow(["year","month","occ_detailed","ind_major","age_band","employed_weighted","n_unweighted"])
        for (occ, ind, band), (ws_, n) in cells.items():
            wtr.writerow([y, mo, occ, ind, band, round(ws_, 2), n])
    print(f"  {mo}{yy}: OK, total employed {tot/1e6:.1f}M, {len(cells)} cells", flush=True)
print("DONE", flush=True)
