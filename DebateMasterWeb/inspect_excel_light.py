import openpyxl
import os

files = [
    "אקסל הסיבובים הגדול - להפצה.xlsx",
    "אקסל מעקב אישי לשיפוט - יעל וולף.xlsx"
]

for filename in files:
    print(f"\n--- Checking {filename} ---")
    if not os.path.exists(filename):
        print("File not found.")
        continue
        
    try:
        wb = openpyxl.load_workbook(filename, read_only=True)
        for sheet_name in wb.sheetnames:
            print(f"\nSheet: {sheet_name}")
            ws = wb[sheet_name]
            # Get first row (headers)
            headers = []
            for row in ws.iter_rows(min_row=1, max_row=1, values_only=True):
                headers = row
                break
            print("Headers:", headers)
            
            # Get next 2 rows of data
            print("First 2 rows of data:")
            count = 0
            for row in ws.iter_rows(min_row=2, max_row=3, values_only=True):
                print(row)
                count += 1
            if count == 0:
                print("(No data frames)")
                
    except Exception as e:
        print(f"Error: {e}")
