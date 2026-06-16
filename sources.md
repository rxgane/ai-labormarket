# Data provenance (pulled 2026-06-12)

| File | Source | Content |
|---|---|---|
| `data/fred_coe.csv` | FRED series COE (BEA NIPA) | Compensation of employees, $B SAAR, quarterly 1947–2026Q1. Latest: $16,077.7B |
| `data/fred_payems.csv` | FRED series PAYEMS (BLS CES) | Total nonfarm employment, thousands. May 2026: 159.0M |
| `data/fred_uspriv.csv` | FRED series USPRIV (BLS CES) | Private nonfarm employment. May 2026: 135.6M |
| `data/bls_oes_wages.json` | BLS public API v1, OES/OEWS series | May 2025 mean hourly wages: all occ $33.54; customer service (43-4051) $22.40; writers (27-3043) $41.39; software dev (15-1252) $71.20; accountants (13-2011) $45.56; lawyers (23-1011) $89.35; fin analysts (13-2051) $56.15; mgmt analysts (13-1111) $54.71 |
| `data/btos_national.xlsx` | Census Bureau BTOS, census.gov/hfp/btos/downloads/National.xlsx | Biweekly national estimates. Q7 "use AI in producing goods/services": Yes = 20.6% (cycle 202611), 19.5–19.8% prior cycles. Q24 expect AI use in 6 months: 23.7% |
| `data/owid_ai_investment.csv` | Our World in Data grapher (Stanford AI Index / Quid) | Global corporate AI investment by type. Total: $218.6B (2024) → $489.6B (2025) |

## Survey constants used (not bulk-downloadable; cited)
- Atlanta Fed/Duke/Richmond CFO Survey (macroblog, 2026-05-06): AI spend $1,358/employee (2025), expected $2,068/employee (2026), employment-weighted; ~$280B aggregate. Distribution: median ≤$200, top decile ≥$2,800; prof/biz services $3,470 vs manufacturing ~$900.
- Ramp Economics Lab "How much does it cost to be AI-pilled?" (June 2026): AI spend per employee per month — median firm $11.38, top 10% $611, top 1% $7,449. Base: card+billpay of 70K+ firms.
- GDPval (arXiv 2510.04374): expert 404 min/$361 per task; grading 109 min/$86 per output; win/tie vs expert 12% (GPT-4o) → 47.6% (Opus 4.1, 2025-09). GPT-5 review-and-redo: 1.39x faster / 1.63x cheaper than unaided experts.
- METR time horizons: ~12h at 50% reliability (mid-2026), doubling ~4 months.
- Epoch AI: inference price at constant capability falling ~10x/yr.

## Known gaps / blocked
- BLS bulk OES files (oesm25nat.zip) blocked for non-browser agents — used API instead.
- Atlanta Fed page 403s WebFetch; numbers via search snippets + Seeking Alpha mirror.
- Firm-level panel (AI spend × payroll) does not exist publicly: Compustat XLR ~20% coverage; BTOS microdata requires FSRDC application.
- GDPval grader times by occupation not in public release — email OpenAI team.
