from app import create_app
from extensions import db

app = create_app()
with app.app_context():
    from models import Motion
    try:
        competitions = db.session.query(Motion.competition).distinct().all()
        print("Competitions:", competitions)
    except Exception as e:
        print("Error querying competitions:", e)
