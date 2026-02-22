import openpyxl
import os

files = [
    "אקסל הסיבובים הגדול - להפצה.xlsx",
    "אקסל מעקב אישי לשיפוט - יעל וולף.xlsx"
]

with open("headers.txt", "w", encoding="utf-8") as f:
    for filename in files:
        f.write(f"\n--- Checking Headers for {filename} ---\n")
        if not os.path.exists(filename):
            f.write("File not found.\n")
            continue
            
        try:
            wb = openpyxl.load_workbook(filename, read_only=True)
            ws = wb.active # Get active sheet
            
            f.write(f"Sheet Name: {ws.title}\n")
            
            # Get first row (headers) and print each
            for row in ws.iter_rows(min_row=1, max_row=1, values_only=True):
                for i, header in enumerate(row):
                    f.write(f"Col {i}: {header}\n")
                break
                
        except Exception as e:
            f.write(f"Error: {e}\n")
