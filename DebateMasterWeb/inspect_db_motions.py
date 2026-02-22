from app import create_app
from extensions import db
from models import Motion

app = create_app()

with app.app_context():
    count = Motion.query.count()
    print(f"Total Motions: {count}")
    
    # Check sample motions
    motions = Motion.query.limit(5).all()
    print("\nSample Motions:")
    for m in motions:
        print(f"ID: {m.id}, Text: {m.text[:30]}..., Year: {m.year}, Lang: {m.language}, Comp: {m.competition}")
        
    # Check year distribution
    null_years = Motion.query.filter(Motion.year == None).count()
    print(f"Motions with NULL year: {null_years}")
    
    total = Motion.query.count()
    print(f"Total: {total}")
    
    # Check if we have valid years
    valid_years = Motion.query.filter(Motion.year != None).count()
    print(f"Motions with Valid Year: {valid_years}")
    
    # Check max/min year
    from sqlalchemy import func
    min_year = db.session.query(func.min(Motion.year)).scalar()
    max_year = db.session.query(func.max(Motion.year)).scalar()
    print(f"Year Range: {min_year} - {max_year}")
    
    # Check specific competition
    search = "האח הגדול"
    results = Motion.query.filter(Motion.competition.ilike(f"%{search}%")).all()
    print(f"\nSearching for '{search}': Found {len(results)}")
    for m in results:
        print(f" - {m.competition} (Year: {m.year})")
