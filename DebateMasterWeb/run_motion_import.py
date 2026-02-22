from app import create_app
from services.import_service import import_motions
import os

app = create_app()

FILENAME = "מושנים מתחרויות ישראליות.xlsx"

with app.app_context():
    if os.path.exists(FILENAME):
        print(f"Importing motions from {FILENAME}...")
        try:
            count = import_motions(FILENAME)
            print(f"Successfully imported {count} new motions!")
        except Exception as e:
            print(f"Error during import: {e}")
    else:
        print(f"File not found: {FILENAME}")
