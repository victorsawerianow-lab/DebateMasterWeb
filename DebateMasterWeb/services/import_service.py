import openpyxl
from datetime import datetime
from extensions import db
from models import DebateRound, JudgingSession, ProblemTag, ProblemCategory, Position, Role, Motion

def parse_date(date_val):
    if isinstance(date_val, datetime):
        return date_val
    try:
        return datetime.strptime(str(date_val), "%Y-%m-%d %H:%M:%S")
    except:
        return datetime.utcnow() # Fallback

def get_or_create_tag(name, category=ProblemCategory.STRATEGY):
    if not name:
        return None
    tag = ProblemTag.query.filter_by(name=name).first()
    if not tag:
        tag = ProblemTag(name=name, category=category)
        db.session.add(tag)
    return tag

    return tag

def import_motions(filepath):
    """
    Imports motions from the 'Motions' Excel file.
    Assumes headers: ..., Info Slide (6), Motion (7), Category (8), ...
    """
    wb = openpyxl.load_workbook(filepath, data_only=True)
    sheet = wb.active
    
    count = 0
    # Skip header (row 1)
    for row in sheet.iter_rows(min_row=2, values_only=True):
        # Check against mapped columns (0-indexed)
        # 1: Date (for Year)
        # 2: Language
        # 4: Competition
        # 6: Info Slide
        # 7: Motion
        # 8: Category
        
        date_val = row[1]
        language_val = row[2]
        competition_val = row[4]
        info_slide = row[6]
        motion_text = row[7]
        category = row[8]
        
        if not motion_text:
            continue
            
        # Extract matches
        year_val = None
        if date_val:
            try:
                if hasattr(date_val, 'year'):
                    year_val = date_val.year
                else:
                    # Try parsing string "DD/MM/YYYY" or similar
                    # Assuming mostly datetime objects from openpyxl
                    dt = datetime.strptime(str(date_val), "%Y-%m-%d %H:%M:%S")
                    year_val = dt.year
            except:
                # Fallback: try regex or just ignore
                pass

        # Avoid duplicates
        existing = Motion.query.filter_by(text=motion_text).first()
        if existing:
            continue
            
        new_motion = Motion(
            text=motion_text,
            info_slide=info_slide,
            category=category if category else "General", # Default if missing
            difficulty=3, # Default difficulty
            language=language_val,
            competition=competition_val,
            year=year_val
        )
        db.session.add(new_motion)
        count += 1
        
    db.session.commit()
    return count

def import_rounds(filepath):
    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb.active # Assuming first sheet
    
    # Headers are on row 1. Data starts row 2.
    # Columns mapping based on headers.txt:
    # 1: Date, 3: Competition, 4: Partner, 5: Judge, 6: Language, 
    # 8: Position, 9: Speaks, 10: Result, 11: Motion, 12: Type
    # 13, 15, 17: Improvement Points (Problem Tags)
    # 18: Preservation Note
    # 20: General Notes

    count = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[1]: # No date, likely empty
            continue
            
        try:
            round_obj = DebateRound(
                date=parse_date(row[1]),
                competition_name=row[3],
                partner_name=row[4],
                judge_name=row[5],
                language=row[6],
                # Map Position/Role roughly or store as string if Enum fails
                # For simplicity, using defaults or simple parsing. 
                # Real implementation might need strict Enum mapping.
                position=Position.OG, # Placeholder, would need detailed mapping logic
                role=Role.PM, # Placeholder
                speaker_points=float(row[9]) if row[9] else 0.0,
                result=int(row[10]) if row[10] else None,
                motion=row[11],
                motion_type=row[12],
                preservation_note=row[18],
                general_notes=row[20]
            )
            
            # Handle Tags
            for idx in [13, 15, 17]:
                if idx < len(row) and row[idx]:
                    tag = get_or_create_tag(row[idx])
                    if tag:
                        round_obj.problems.append(tag)
            
            db.session.add(round_obj)
            count += 1
        except Exception as e:
            print(f"Skipping row due to error: {e}")

    db.session.commit()
    return count

def import_judging(filepath):
    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb.active
    
    # Headers on row 5 (0-indexed -> row 4?). Data starts row 6.
    # Mapping based on typical Judging excel structure (need to be flexible)
    
    count = 0
    for row in ws.iter_rows(min_row=6, values_only=True):
        if not row[0]: 
            continue
            
        try:
            # Assuming widely standard columns or based on user info
            # Update this mapping as we refine the "Judging" excel logic
            session = JudgingSession(
                date=datetime.utcnow(), # Placeholder if date col missing
                motion=str(row[3]) if len(row) > 3 else "Unknown",
                role="Wing", # Placeholder
                competition_type="Unknown"
            )
            db.session.add(session)
            count += 1
        except Exception as e:
            print(f"Skipping judging row: {e}")
            
    db.session.commit()
    return count
