from openpyxl import load_workbook

WB_PATH = 'docs/api_payloads.xlsx'

wb = load_workbook(WB_PATH)
print('Workbook:', WB_PATH)
print('Sheets:')
for name in wb.sheetnames:
    print('- ' + name)
    ws = wb[name]
    # collect first 3 non-empty rows
    rows = []
    for row in ws.iter_rows(values_only=True):
        if any(cell is not None and str(cell).strip() != '' for cell in row):
            rows.append(row)
        if len(rows) >= 3:
            break
    for r in rows:
        print('   ', r)

print('\nDone')
