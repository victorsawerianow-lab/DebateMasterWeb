```python
from app import create_app
from extensions import db
from models import ProblemTag, ProblemCategory, Motion

def seed_database():
    app = create_app()
    with app.app_context():
        # Check if data exists
        if ProblemTag.query.first() or Motion.query.first(): # Check for both ProblemTag and Motion
            print("Database already seeded.")
            # Optional: Allow re-seeding or appending, but for now safety first
            # return 

        problems = [
            # Style
            {"name": "Speaking too fast", "category": ProblemCategory.STYLE},
            {"name": "Lack of eye contact", "category": ProblemCategory.STYLE},
            {"name": "Monotone voice", "category": ProblemCategory.STYLE},
            {"name": "Over-reliance on notes", "category": ProblemCategory.STYLE},
            {"name": "Aggressive tone", "category": ProblemCategory.STYLE},
            
            # Content
            {"name": "Lack of mechanisms", "category": ProblemCategory.CONTENT},
            {"name": "Unclear impacts", "category": ProblemCategory.CONTENT},
            {"name": "Assertion without evidence", "category": ProblemCategory.CONTENT},
            {"name": "Strawmanning opposition", "category": ProblemCategory.CONTENT},
            {"name": "Missing comparative", "category": ProblemCategory.CONTENT},
            
            # Strategy
            {"name": "No roadmap", "category": ProblemCategory.STRATEGY},
            {"name": "Dropped extension", "category": ProblemCategory.STRATEGY},
            {"name": "Time management", "category": ProblemCategory.STRATEGY},
            {"name": "Wrong strategic concession", "category": ProblemCategory.STRATEGY},
            {"name": "Not engaging with best case", "category": ProblemCategory.STRATEGY},
            
            # Teamwork
            {"name": "Contradicting partner", "category": ProblemCategory.TEAMWORK},
            {"name": "Knife (contradicting OG/OO)", "category": ProblemCategory.TEAMWORK},
            {"name": "Passivity during prep", "category": ProblemCategory.TEAMWORK},
            {"name": "Lack of communication", "category": ProblemCategory.TEAMWORK},
            {"name": "Hogging prep time", "category": ProblemCategory.TEAMWORK},
        ]

        motions = [
            {"text": "This House Would ban private schools.", "category": "Education", "difficulty": 1, "year": 2023},
            {"text": "This House Believes That the feminist movement should oppose the glorification of career success.", "category": "Social Justice", "difficulty": 2, "year": 2022},
            {"text": "This House Would replace all welfare with a Universal Basic Income.", "category": "Economics", "difficulty": 3, "year": 2021},
            {"text": "This House Believes That developing nations should nationalize their natural resources.", "category": "IR", "difficulty": 4, "year": 2020},
            {"text": "This House Supports the use of 'aggressive' negotiation tactics by trade unions.", "category": "Labor", "difficulty": 2, "year": 2024},
            {"text": "This House Regrets the narrative that love is the most important source of happiness.", "category": "Social", "difficulty": 3, "year": 2019},
            {"text": "This House Would forcefully relocate populations from areas prone to recurring natural disasters.", "category": "Environment", "difficulty": 4, "year": 2023},
            {"text": "This House Believes That artists have a moral obligation to be political.", "category": "Art & Culture", "difficulty": 2, "year": 2021},
            {
                "text": "This House, as a parent from a minority group, would raise their child in an ethnic enclave rather than a mixed neighborhood.", 
                "category": "Minority Rights", 
                "difficulty": 5, 
                "year": 2022, 
                "info_slide": "An ethnic enclave is a geographic area with high ethnic concentration, characteristic cultural identity, and economic activity."
            },
            {"text": "This House Would abolish the UN Security Council.", "category": "IR", "difficulty": 3, "year": 2020}
        ]

        for p_data in problems:
            if not ProblemTag.query.filter_by(name=p_data["name"]).first():
                tag = ProblemTag(name=p_data["name"], category=p_data["category"])
                db.session.add(tag)
                
        for m_data in motions:
            if not Motion.query.filter_by(text=m_data["text"]).first():
                motion = Motion(
                    text=m_data["text"],
                    category=m_data["category"],
                    difficulty=m_data["difficulty"],
                    year=m_data["year"],
                    info_slide=m_data.get("info_slide")
                )
                db.session.add(motion)

        db.session.commit()
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
```
