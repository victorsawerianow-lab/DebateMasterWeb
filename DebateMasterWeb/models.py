from extensions import db
from datetime import datetime
import enum

class ProblemCategory(enum.Enum):
    STYLE = 'Style'
    CONTENT = 'Content'
    STRATEGY = 'Strategy'
    TEAMWORK = 'Teamwork'

class Position(enum.Enum):
    OG = 'OG'
    OO = 'OO'
    CG = 'CG'
    CO = 'CO'

class Role(enum.Enum):
    PM = 'PM'
    DPM = 'DPM'
    LO = 'LO'
    DLO = 'DLO'
    MEMBER_GOV = 'Member Gov'
    MEMBER_OPP = 'Member Opp'
    WHIP_GOV = 'Whip Gov'
    WHIP_OPP = 'Whip Opp'

# Association Table for Many-to-Many between DebateRound and ProblemTag
round_problems = db.Table('round_problems',
    db.Column('round_id', db.Integer, db.ForeignKey('debate_round.id'), primary_key=True),
    db.Column('problem_id', db.Integer, db.ForeignKey('problem_tag.id'), primary_key=True)
)

class ProblemTag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.Enum(ProblemCategory), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    usage_count = db.Column(db.Integer, default=0)

    def __repr__(self):
        return f'<ProblemTag {self.name}>'

class DebateRound(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    motion = db.Column(db.String(255), nullable=False)
    competition_name = db.Column(db.String(100))
    partner_name = db.Column(db.String(100))
    judge_name = db.Column(db.String(100))
    position = db.Column(db.Enum(Position), nullable=False)
    role = db.Column(db.Enum(Role), nullable=False)
    result = db.Column(db.Integer) # 1-4
    speaker_points = db.Column(db.Float)
    preservation_note = db.Column(db.Text) # "What I did well"
    language = db.Column(db.String(50)) # From Excel
    motion_type = db.Column(db.String(50)) # From Excel
    general_notes = db.Column(db.Text) # From Excel "General Notes"
    
    # New fields for Questionnaire
    round_number = db.Column(db.Integer)
    opponent_1 = db.Column(db.String(100))
    opponent_2 = db.Column(db.String(100))
    opponent_3 = db.Column(db.String(100))

    problems = db.relationship('ProblemTag', secondary=round_problems, lazy='subquery',
        backref=db.backref('rounds', lazy=True))

    def __repr__(self):
        return f'<DebateRound {self.motion[:20]}...>'

class JudgingSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    motion = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50)) # Chair, Wing, etc.
    my_call = db.Column(db.String(100)) # e.g. "OG>OO>CG>CO"
    final_call = db.Column(db.String(100))
    gap_analysis = db.Column(db.Text)
    learning_goal = db.Column(db.Text)
    competition_type = db.Column(db.String(100)) # From Excel

    def __repr__(self):
        return f'<JudgingSession {self.motion[:20]}...>'

class Motion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50)) # Econ, IR, Social, etc.
    difficulty = db.Column(db.Integer) # 1-5
    year = db.Column(db.Integer)
    info_slide = db.Column(db.Text)
    language = db.Column(db.String(50)) # Hebrew/English
    competition = db.Column(db.String(100)) # e.g. EUDC 2023
    
    def __repr__(self):
        return f'<Motion {self.text[:20]}...>'

class MatterBank(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    actor_entity = db.Column(db.String(255), nullable=False) # e.g., "State-Owned Enterprises"
    incentive_structures = db.Column(db.Text, nullable=False) # JSON array of motives
    external_restrictions = db.Column(db.Text, nullable=False) # JSON array of barriers
    historical_manifestation = db.Column(db.Text, nullable=False) # Concrete factual evidence
    
    def __repr__(self):
        return f'<MatterBank {self.actor_entity}>'

# =====================================================================
# PHASE 6: ADVANCED AI EVALUATOR MODELS
# =====================================================================

class PrepSession(db.Model):
    __tablename__ = 'prep_sessions'
    id = db.Column(db.Integer, primary_key=True)
    motion = db.Column(db.String(255), nullable=True) 
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    arguments = db.relationship('Argument', backref='prep_session', lazy=True, cascade="all, delete-orphan")

class Argument(db.Model):
    """
    Core Argument Structure based on the 'Linear Flow' blueprint.
    """
    __tablename__ = 'arguments'
    
    id = db.Column(db.Integer, primary_key=True)
    prep_session_id = db.Column(db.Integer, db.ForeignKey('prep_sessions.id'), nullable=False)
    
    # Core Components
    label = db.Column(db.String(255), nullable=False)
    characterization = db.Column(db.Text, nullable=False) # e.g., "Actors are rational but resource-scarce"
    problem_root = db.Column(db.Text, nullable=False)
    impact_description = db.Column(db.Text, nullable=False)
    
    # Relationships
    mechanisms = db.relationship('Mechanism', backref='argument', lazy=True, cascade="all, delete-orphan")
    weighing_metrics = db.relationship('Weighing', backref='argument', lazy=True, cascade="all, delete-orphan")
    rebuttals = db.relationship('Rebuttal', backref='argument', lazy=True, cascade="all, delete-orphan")
    
    # AI Feedback Storage (Using SQLite compatible JSON)
    latest_ai_critique = db.Column(db.JSON, nullable=True)

class Mechanism(db.Model):
    __tablename__ = 'mechanisms'
    id = db.Column(db.Integer, primary_key=True)
    argument_id = db.Column(db.Integer, db.ForeignKey('arguments.id'), nullable=False)
    layer_sequence = db.Column(db.Integer, nullable=False) 
    mechanism_type = db.Column(db.String(50)) # Economic, Psychological, Political, etc.
    explanation = db.Column(db.Text, nullable=False)

class Weighing(db.Model):
    """
    FEATURE 1: The Weighing Matrix.
    Forces the debater to explicitly weigh their impact using BP metrics.
    """
    __tablename__ = 'weighing_metrics'
    id = db.Column(db.Integer, primary_key=True)
    argument_id = db.Column(db.Integer, db.ForeignKey('arguments.id'), nullable=False)
    
    # Must be one of: 'Scale', 'Severity/Intensity', 'Probability', 'Reversibility', 'Vulnerability of Actor'
    metric_type = db.Column(db.String(50), nullable=False)
    target_opposition_case = db.Column(db.String(255), nullable=False) # Who are we weighing against?
    explanation = db.Column(db.Text, nullable=False) # 'Even if their case is true, ours matters more because...'

class Rebuttal(db.Model):
    """
    FEATURE 2: The Engagement Engine.
    Forces debaters to track their defensive and offensive engagement.
    """
    __tablename__ = 'rebuttals'
    id = db.Column(db.Integer, primary_key=True)
    argument_id = db.Column(db.Integer, db.ForeignKey('arguments.id'), nullable=False)
    
    target_team = db.Column(db.String(10), nullable=False) # 'OG', 'OO', 'CG', 'CO'
    charitable_reading = db.Column(db.Text, nullable=False) # Forces debater to state the opponent's best case
    refutation = db.Column(db.Text, nullable=False)
    is_mitigation = db.Column(db.Boolean, default=True) # True = mitigation, False = complete destruction

