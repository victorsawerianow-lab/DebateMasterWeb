from app import create_app
from extensions import db
from models import Motion
from services.import_service import import_motions
import os

app = create_app()
FILENAME = "מושנים מתחרויות ישראליות.xlsx"

with app.app_context():
    print("Clearing existing motions...")
    try:
        num_deleted = db.session.query(Motion).delete()
        db.session.commit()
        print(f"Deleted {num_deleted} motions.")
    except Exception as e:
        print(f"Error clearing table: {e}")
        
    print(f"Re-importing from {FILENAME}...")
    if os.path.exists(FILENAME):
        try:
            count = import_motions(FILENAME)
            print(f"Successfully re-imported {count} motions with new metadata!")
        except Exception as e:
            print(f"Error during import: {e}")
    else:
        print(f"File not found: {FILENAME}")
