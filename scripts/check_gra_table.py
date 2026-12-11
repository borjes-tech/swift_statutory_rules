#!/usr/bin/env python3
"""Check countries/gm/gra_income_tax_table_2025.csv: shape, then the pack's table emulation against every row.

Usage: python3 -I scripts/check_gra_table.py [csv]. Exit 1 on any problem. Expected: one known difference, the first
taxed row (D3,000.01-3,005.00), where GRA prints 0.25 and the emulation gives 0.00 (see paye_2025_r2.json).
"""
import csv, sys
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_CEILING

path = sys.argv[1] if len(sys.argv) > 1 else "countries/gm/gra_income_tax_table_2025.csv"
BANDS = [(36000, "0"), (46000, "0.05"), (56000, "0.1"), (66000, "0.15"), (76000, "0.2"), (None, "0.25")]
STEP, PERIODS, KNOWN = D(5), D(12), {"3005.00"}

def bracket(x):
    tax, low = D(0), D(0)
    for up, rate in BANDS:
        top = x if up is None else min(x, D(up))
        if top > low:
            tax += (top - low) * D(rate)
        if up is None or x <= up:
            break
        low = D(up)
    return tax

def emulate(pay):  # the pack's table_step > 0 branch
    start = ((pay / STEP).to_integral_value(ROUND_CEILING) - 1) * STEP * PERIODS
    slope = (bracket(start) - bracket(start - D("0.01"))) * 100 * STEP * PERIODS
    return ((bracket(start) + slope) / PERIODS).quantize(D("0.01"), ROUND_HALF_UP)

rows = [(D(r["from"]), D(r["to"]), D(r["tax"])) for r in csv.DictReader(open(path))]
problems = []
if len(rows) != 19401: problems.append(f"{len(rows)} rows, expected 19401")
for i, (f, t, tax) in enumerate(rows):
    if i and f != rows[i - 1][1] + D("0.01"): problems.append(f"gap/overlap before {f}")
    if i > 0 and t - f != D("4.99"): problems.append(f"row {f}-{t} is not D5 wide")
    if i and tax < rows[i - 1][2]: problems.append(f"tax falls at {f}")
    if str(t) not in KNOWN and i and emulate(t) != tax: problems.append(f"{f}-{t}: table {tax}, emulation {emulate(t)}")
for p in problems[:20]: print(p)
print(f"{len(rows)} rows, {len(problems)} problems")
sys.exit(1 if problems else 0)
