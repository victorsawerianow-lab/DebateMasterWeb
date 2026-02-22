import openpyxl

file_path = "מושנים מתחרויות ישראליות.xlsx"

try:
    workbook = openpyxl.load_workbook(file_path, data_only=True)
    sheet = workbook.active
    
    # Get header row (assuming row 1)
    headers = [cell.value for cell in sheet[1]]
    for i, h in enumerate(headers):
        print(f"{i}: {h}")
    
    # Print first row of data to see example values
    print("\nFirst data row:")
    for row in sheet.iter_rows(min_row=2, max_row=2, values_only=True):
        print(row)
        
except Exception as e:
    print(f"Error: {e}")
