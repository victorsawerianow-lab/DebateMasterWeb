import pandas as pd
import os

# Define filenames
rounds_file = "אקסל הסיבובים הגדול - להפצה.xlsx"
judging_file = "אקסל מעקב אישי לשיפוט - יעל וולף.xlsx"

def inspect_excel(filename):
    print(f"\n--- Inspecting {filename} ---")
    if not os.path.exists(filename):
        print(f"File not found: {filename}")
        return

    try:
        # Read the first few rows
        df = pd.read_excel(filename)
        print("Columns:", df.columns.tolist())
        print("\nFirst 3 rows:")
        print(df.head(3).to_string())
        
        # Check specific sheets if multiple exist
        xls = pd.ExcelFile(filename)
        print("\nSheet names:", xls.sheet_names)
        
    except Exception as e:
        print(f"Error reading {filename}: {e}")

if __name__ == "__main__":
    inspect_excel(rounds_file)
    inspect_excel(judging_file)
