from app import create_app
from extensions import db

# Import all models to ensure SQLAlchemy knows about them
from models import Motion, DebateRound, JudgingSession, ProblemTag, MatterBank
from models import PrepSession, Argument, Mechanism, Weighing, Rebuttal

def apply_new_tables():
    app = create_app()
    with app.app_context():
        # create_all() safely ignores tables that already exist
        db.create_all()
        print("Successfully created any missing tables (including PrepSession, Argument, Mechanism, Weighing, Rebuttal) without dropping existing data.")

if __name__ == "__main__":
    apply_new_tables()
