import openpyxl

filename = "אקסל מעקב אישי לשיפוט - יעל וולף.xlsx"
print(f"--- Checking first 5 rows of {filename} ---")

try:
    wb = openpyxl.load_workbook(filename, read_only=True)
    ws = wb.active
    
    for i, row in enumerate(ws.iter_rows(min_row=1, max_row=5, values_only=True)):
        print(f"Row {i+1}: {row}")
        
except Exception as e:
    print(f"Error: {e}")
