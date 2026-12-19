"""Build assignment_financials.json from the full Excel dataset.
Extracts current + prior-quarter financials for every record.
Run from project root: python scripts/build_financials.py
"""
import openpyxl, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / 'database' / 'Shreyas_ECE421A_Clean_Assignment_Dataset.xlsx'
OUT  = ROOT / 'backend' / 'data' / 'assignment_financials.json'

wb = openpyxl.load_workbook(str(XLSX), read_only=True, data_only=True)
ws = wb['Raw_Data']
rows = list(ws.iter_rows(values_only=True))
h = rows[0]
c = {hh: i for i, hh in enumerate(h) if hh}

def pct(v):
    """Convert decimal (0.051) to percent (5.1)."""
    if isinstance(v, (int, float)):
        return round(v * 100, 1)
    return None

def num(v):
    if isinstance(v, (int, float)):
        return round(float(v), 2)
    return None

# Group by company symbol in document order (already chronological)
company_rows = defaultdict(list)
for row in rows[1:]:
    rid = row[c['Record_ID']]
    if not rid:
        continue
    sym = row[c['NSE_Symbol']]
    company_rows[sym].append(row)

lookup = {}

for sym, timeline in company_rows.items():
    for i, row in enumerate(timeline):
        rid = row[c['Record_ID']]
        if not rid:
            continue

        # Current quarter financials (what THIS announcement reported)
        cur = {
            'sales':       num(row[c['Sales_INR_Cr']]),
            'ebitda':      num(row[c['EBITDA_INR_Cr']]),
            'pat':         num(row[c['PAT_INR_Cr']]),
            'eps':         num(row[c['EPS_INR']]),
            'opm':         pct(row[c['OPM']]),
            'sales_yoy':   pct(row[c['Sales_YoY']]),
            'ebitda_yoy':  pct(row[c['EBITDA_YoY']]),
            'pat_yoy':     pct(row[c['PAT_YoY']]),
            'fund_label':  row[c['Fundamental_Label']],
            'split':       row[c['Dataset_Split']],
            'quarter':     str(row[c['Quarter']]) if row[c['Quarter']] else None,
        }

        # PRIOR quarter financials (what was KNOWN before this announcement)
        lag = {}
        if i > 0:
            prev = timeline[i - 1]
            # Use stored YoY if available, else compute from same quarter prior year (4 rows back)
            lag_sales_yoy  = pct(prev[c['Sales_YoY']])
            lag_ebitda_yoy = pct(prev[c['EBITDA_YoY']])
            lag_pat_yoy    = pct(prev[c['PAT_YoY']])

            # If stored YoY is null, compute from 4-quarters-ago row
            if lag_sales_yoy is None and i >= 5:
                yoy_row = timeline[i - 5]  # same quarter last year (prev row's -4)
                ps = num(prev[c['Sales_INR_Cr']])
                ys = num(yoy_row[c['Sales_INR_Cr']])
                if ps and ys and ys != 0:
                    lag_sales_yoy = round((ps - ys) / abs(ys) * 100, 1)
            if lag_ebitda_yoy is None and i >= 5:
                yoy_row = timeline[i - 5]
                pe = num(prev[c['EBITDA_INR_Cr']])
                ye = num(yoy_row[c['EBITDA_INR_Cr']])
                if pe and ye and ye != 0:
                    lag_ebitda_yoy = round((pe - ye) / abs(ye) * 100, 1)
            if lag_pat_yoy is None and i >= 5:
                yoy_row = timeline[i - 5]
                pp2 = num(prev[c['PAT_INR_Cr']])
                yp  = num(yoy_row[c['PAT_INR_Cr']])
                if pp2 is not None and yp is not None and yp != 0:
                    lag_pat_yoy = round((pp2 - yp) / abs(yp) * 100, 1)

            lag = {
                'lag_sales':       num(prev[c['Sales_INR_Cr']]),
                'lag_ebitda':      num(prev[c['EBITDA_INR_Cr']]),
                'lag_pat':         num(prev[c['PAT_INR_Cr']]),
                'lag_eps':         num(prev[c['EPS_INR']]),
                'lag_opm':         pct(prev[c['OPM']]),
                'lag_sales_yoy':   lag_sales_yoy,
                'lag_ebitda_yoy':  lag_ebitda_yoy,
                'lag_pat_yoy':     lag_pat_yoy,
                'lag_fund_label':  prev[c['Fundamental_Label']],
                'lag_quarter':     str(prev[c['Quarter']]) if prev[c['Quarter']] else None,
            }

        lookup[rid] = {**cur, **lag}

# Save
with open(str(OUT), 'w', encoding='utf-8') as f:
    json.dump(lookup, f, indent=2, default=str)

has_lag_opm = sum(1 for v in lookup.values() if v.get('lag_opm') is not None)
has_lag_sales = sum(1 for v in lookup.values() if v.get('lag_sales') is not None)
has_opm = sum(1 for v in lookup.values() if v.get('opm') is not None)
print(f"Total records: {len(lookup)}")
print(f"With current OPM: {has_opm}")
print(f"With prior-quarter sales: {has_lag_sales}")
print(f"With prior-quarter OPM: {has_lag_opm}")
print(f"Saved to: {OUT}")

# Sample output
for key in ['BAJFINANCE_20260930', 'LT_20260630', 'HEROMOTOCO_20260930']:
    if key in lookup:
        d = lookup[key]
        print(f"\n{key}:")
        print(f"  lag_sales={d.get('lag_sales')} Cr  lag_sales_yoy={d.get('lag_sales_yoy')}%")
        print(f"  lag_pat={d.get('lag_pat')} Cr  lag_opm={d.get('lag_opm')}%")
        print(f"  lag_fund_label={d.get('lag_fund_label')}  lag_quarter={d.get('lag_quarter')}")
        print(f"  current opm={d.get('opm')}%  fund_label={d.get('fund_label')}")
