import os
import json
from glob import glob

try:
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
except Exception:
    raise SystemExit("openpyxl is required. Install with: pip install openpyxl")

ROOT = os.path.abspath(os.path.dirname(__file__) + os.sep + '..')
INPUT_DIR = os.path.join(ROOT, 'tests', 'inputs')
DOCS_DIR = os.path.join(ROOT, 'docs')
OUT_XLSX = os.path.join(DOCS_DIR, 'api_payloads.xlsx')

os.makedirs(DOCS_DIR, exist_ok=True)

files = glob(os.path.join(INPUT_DIR, '*.json'))
if not files:
    print('No input json files found in', INPUT_DIR)

wb = Workbook()
# remove default sheet
default = wb.active
wb.remove(default)

for file in sorted(files):
    name = os.path.splitext(os.path.basename(file))[0]
    # sheet names must be <= 31 chars
    sheet_name = name[:31]
    ws = wb.create_sheet(title=sheet_name)

    with open(file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # header
    ws.append(['Parameter', 'Type', 'Example'])

    if isinstance(data, dict):
        for key, val in data.items():
            t = type(val).__name__
            example = json.dumps(val, ensure_ascii=False) if isinstance(val, (dict, list)) else str(val)
            ws.append([key, t, example])
    else:
        # top-level not a dict, show as sample
        ws.append(['<payload>', type(data).__name__, json.dumps(data, ensure_ascii=False)])

    # Add a blank row and then a merged cell with full sample JSON
    start_row = ws.max_row + 2
    ws.cell(row=start_row, column=1, value='Sample JSON (pretty printed)')
    sample_text = json.dumps(data, ensure_ascii=False, indent=2)
    # write the sample JSON starting on next row
    for i, line in enumerate(sample_text.splitlines(), start=1):
        ws.cell(row=start_row + i, column=1, value=line)

    # autosize columns (simple heuristic)
    for col in range(1, 4):
        max_length = 0
        col_letter = get_column_letter(col)
        for cell in ws[col_letter]:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max(50, max_length + 2), 100)

wb.save(OUT_XLSX)
print('Wrote', OUT_XLSX)
