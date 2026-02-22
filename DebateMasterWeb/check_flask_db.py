from app import create_app
from extensions import db

app = create_app()
with app.app_context():
    print("Database URI:", app.config['SQLALCHEMY_DATABASE_URI'])
    print("DB Engine URL:", db.engine.url)
    
    # Try querying one motion to see if it throws the error
    try:
        from models import Motion
        m = Motion.query.first()
        print("First motion:", m)
    except Exception as e:
        print("Error querying motion:", e)
