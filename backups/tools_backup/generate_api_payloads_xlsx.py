#!/usr/bin/env python3
"""Generate docs/api_payloads.xlsx from docs/api_payloads.csv.

Creates an Excel workbook with one sheet named 'payloads' containing the CSV rows.
If available, uses pandas (preferred) for robust CSV->XLSX conversion. Falls back to openpyxl if pandas is missing.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / 'docs' / 'api_payloads.csv'
XLSX_PATH = ROOT / 'docs' / 'api_payloads.xlsx'

def using_pandas():
    try:
        import pandas as pd
        return pd
    except Exception:
        return None

def write_with_pandas(pd):
    df = pd.read_csv(CSV_PATH)
    # If there's a column that contains JSON strings, try to pretty-format them into new column
    # We'll keep original CSV structure but pretty-print 'example' if present
    if 'example' in df.columns:
        def try_pretty(j):
            import json
            try:
                obj = json.loads(j) if isinstance(j, str) and j.strip().startswith('{') else None
                return json.dumps(obj, indent=2, ensure_ascii=False) if obj is not None else j
            except Exception:
                return j
        df['example_pretty'] = df['example'].apply(try_pretty)
    df.to_excel(XLSX_PATH, index=False, sheet_name='payloads', engine='openpyxl')

def write_with_openpyxl():
    try:
        import csv
        from openpyxl import Workbook
    except Exception as e:
        print('Neither pandas nor openpyxl available:', e)
        sys.exit(2)

    wb = Workbook()
    ws = wb.active
    ws.title = 'payloads'

    with open(CSV_PATH, 'r', encoding='utf-8', newline='') as fh:
        reader = csv.reader(fh)
        for r_idx, row in enumerate(reader, start=1):
            for c_idx, val in enumerate(row, start=1):
                ws.cell(row=r_idx, column=c_idx, value=val)

    wb.save(XLSX_PATH)

def main():
    if not CSV_PATH.exists():
        print('Missing CSV at', CSV_PATH)
        sys.exit(1)

    pd = using_pandas()
    if pd:
        try:
            write_with_pandas(pd)
            print('Wrote', XLSX_PATH)
            return
        except Exception as e:
            print('pandas path failed, falling back to openpyxl:', e)

    write_with_openpyxl()
    print('Wrote', XLSX_PATH)


if __name__ == '__main__':
    main()
