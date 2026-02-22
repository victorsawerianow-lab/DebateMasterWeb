from app import create_app
from extensions import db
from models import Motion

app = create_app()

with app.app_context():
    # Only create tables that don't exist
    db.create_all()
    print("Database tables updated (Motion table created if missing).")
