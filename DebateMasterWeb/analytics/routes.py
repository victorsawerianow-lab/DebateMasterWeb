from flask import Blueprint, render_template, request, redirect, url_for, flash
from extensions import db
import os
from datetime import datetime
from models import ProblemTag, DebateRound, JudgingSession, Position, Role

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/dashboard')
def dashboard():
    # Metric 1: Top 3 Recurring Problems
    top_problems = ProblemTag.query.order_by(ProblemTag.usage_count.desc()).limit(3).all()
    
    # Metric 2: Win Rate by Position (Placeholder logic, needs real data structure or query)
    # For now, we'll pass some dummy data or empty if no rounds
    rounds = DebateRound.query.all()
    
    # Calculate simple win rate (Results 1 & 2 = Win/Top Half?) 
    # Let's assume Result 1 is 1st, 2 is 2nd. 1st & 2nd = Top Half.
    # Group by position
    
    # Metric 3: Judging Accuracy
    # Count sessions where my_call == final_call
    sessions = JudgingSession.query.all()
    accurate_calls = sum(1 for s in sessions if s.my_call == s.final_call)
    total_sessions = len(sessions)
    accuracy = (accurate_calls / total_sessions * 100) if total_sessions > 0 else 0

    return render_template('analytics/dashboard.html', 
                           top_problems=top_problems,
                           accuracy=round(accuracy, 1),
                           total_sessions=total_sessions)

@analytics_bp.route('/feedback', methods=['GET', 'POST'])
@analytics_bp.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        # Process form data
        try:
            # Page 1 Data
            date_str = request.form.get('date')
            round_obj = DebateRound(
                date=datetime.strptime(date_str, "%Y-%m-%d") if date_str else datetime.utcnow(),
                round_number=int(request.form.get('round_number', 0)),
                competition_name=request.form.get('competition_name'),
                partner_name=request.form.get('partner_name'),
                judge_name=request.form.get('judge_name'),
                language=request.form.get('language'),
                position=request.form.get('position'), # Assuming string map works or DB is loose
                # Handle Role Mapping (1/2 -> Generic PM/DPM logic or just store as string for now if Enum issues)
                # For simplicity, if database expects Enum 'PM', 'LO' etc, we might need mapping.
                # But earlier 'import_rounds' used loose mapping. Let's assume loose or update models later.
                # Actually, let's map 1/2 + Position to Role if possible, or just ignore exact Role Enum for now.
                # *Simplification*: We'll leave `role` empty or pick a default based on speaker 1/2+Side.
                
                speaker_points=float(request.form.get('speaker_points') or 0),
                result=int(request.form.get('result', 4)),
                motion=request.form.get('motion'),
                
                # Page 2 Data
                motion_type=request.form.get('motion_type'),
                
                # Positive Feedback (Combine)
                preservation_note = f"1. {request.form.get('positive_1', '')}\n2. {request.form.get('positive_2', '')}",
                
                # Opponents
                opponent_1=request.form.get('opponent_1'),
                opponent_2=request.form.get('opponent_2'),
                opponent_3=request.form.get('opponent_3')
            )
            
            # Map Speaker 1/2 + Position to Role strictly for Enum?
            # OG+1=PM, OG+2=DPM, OO+1=LO, OO+2=DLO, CG+1=Member, CG+2=Whip...
            pos = request.form.get('position')
            spk = request.form.get('speaker_role')
            if pos and spk:
                if pos == 'OG': round_obj.role = Role.PM if spk == '1' else Role.DPM
                elif pos == 'OO': round_obj.role = Role.LO if spk == '1' else Role.DLO
                elif pos == 'CG': round_obj.role = Role.MG if spk == '1' else Role.GW
                elif pos == 'CO': round_obj.role = Role.MO if spk == '1' else Role.OW
            
            # Problems (3 Rows)
            for i in range(1, 4):
                pid = request.form.get(f'problem_{i}')
                if pid:
                    tag = ProblemTag.query.get(pid)
                    if tag:
                        round_obj.problems.append(tag)
                        tag.usage_count += 1
            
            db.session.add(round_obj)
            db.session.commit()
            flash("Round saved successfully!")
            
        except Exception as e:
            flash(f"Error saving round: {e}")
            return redirect(result.request.url) # Retry
        
        return redirect(url_for('analytics.dashboard'))

    # GET: Show form
    all_problems = ProblemTag.query.all()
    return render_template('analytics/feedback.html', problems=all_problems)

@analytics_bp.route('/import', methods=['GET', 'POST'])
def import_data():
    if request.method == 'POST':
        file = request.files.get('file')
        import_type = request.form.get('type')
        
        if not file or not file.filename:
            flash('No file selected')
            return redirect(request.url)
            
        filename = file.filename
        filepath = os.path.join('instance', filename) # Temp save
        file.save(filepath)
        
        from services.import_service import import_rounds, import_judging
        
        count = 0
        if import_type == 'rounds':
            count = import_rounds(filepath)
            flash(f'Successfully imported {count} rounds!')
        elif import_type == 'judging':
            count = import_judging(filepath)
            flash(f'Successfully imported {count} judging sessions!')
            
        if os.path.exists(filepath):
            os.remove(filepath)
            
        return redirect(url_for('analytics.dashboard'))
        
    return render_template('analytics/import.html')

@analytics_bp.route('/rounds')
def rounds_grid():
    # Fetch all rounds sorted by date desc
    all_rounds = DebateRound.query.order_by(DebateRound.date.desc()).all()
    return render_template('analytics/rounds_grid.html', rounds=all_rounds)


