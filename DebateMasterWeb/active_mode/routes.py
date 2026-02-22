from flask import Blueprint, render_template, request

active_bp = Blueprint('active_mode', __name__)

@active_bp.route('/prep')
def prep_room():
    return render_template('active/prep.html')

@active_bp.route('/motions')
def motions_page():
    from models import Motion
    from extensions import db
    # Fetch unique competitions for datalist
    competitions = db.session.query(Motion.competition).distinct().all()
    competitions_list = sorted([c[0] for c in competitions if c[0]])
    return render_template('active/motions.html', competitions=competitions_list)

@active_bp.route('/motions/generate')
def generate_motion():
    from models import Motion
    import random
    from sqlalchemy import or_
    
    # Get parameters
    count = int(request.args.get('count', 1))
    category = request.args.get('category')
    competition = request.args.get('competition')
    start_year = request.args.get('start_year')
    end_year = request.args.get('end_year')
    language = request.args.get('language')
    search_query = request.args.get('query')
    
    query = Motion.query
    
    # Apply Filters
    print(f"DEBUG: Filters - Cat: {category}, Comp: {competition}, Year: {start_year}-{end_year}, Lang: {language}, Query: {search_query}")
    
    if category:
        query = query.filter(Motion.category.ilike(f"%{category}%"))
    
    if competition:
        query = query.filter(Motion.competition.ilike(f"%{competition}%"))
        
    if start_year:
        # If year filter is active, exclude NULL years? Or include them? 
        # For now, strict filtering as requested. 
        # But if DB has 0 years, this kills everything.
        # Let's check if the Motion.year is actually populated.
        query = query.filter(Motion.year >= int(start_year))
    if end_year:
        query = query.filter(Motion.year <= int(end_year))
        
    if language:
        # "Any" sends empty string, so this block won't run.
        # But if specific lang chosen:
        query = query.filter(Motion.language.ilike(f"%{language}%"))
        
    if search_query:
        query = query.filter(Motion.text.ilike(f"%{search_query}%"))
             
    all_matches = query.all()
    print(f"DEBUG: Found {len(all_matches)} matches")
    
    if not all_matches:
        return "<div class='text-center text-red-500 font-bold p-4'>No motions found matching your criteria.</div>"
        
    # Select random motions
    selected_motions = []
    if len(all_matches) <= count:
        selected_motions = all_matches
    else:
        selected_motions = random.sample(all_matches, count)
        
    return render_template('active/partials/motion_result.html', motions=selected_motions)

@active_bp.route('/speech/<role>')
def speech_template(role):
    # Normalize role for template logic if needed, but passing directly for now
    return render_template('active/speech.html', role=role)

@active_bp.route('/flow')
def flow_grid():
    return render_template('active/flow.html')

@active_bp.route('/judge')
def judge_mode():
    return render_template('active/judge.html')

@active_bp.route('/matter', methods=['GET', 'POST'])
def matter_bank():
    if request.method == 'POST':
        import json
        from models import MatterBank
        from extensions import db
        
        # In a real setup, we would parse structured JSON from the frontend
        # For this prototype, we'll extract form fields or accept a JSON payload
        data = request.get_json()
        if data:
            new_matter = MatterBank(
                actor_entity=data.get('actor_entity', ''),
                incentive_structures=json.dumps(data.get('incentives', [])),
                external_restrictions=json.dumps(data.get('restrictions', [])),
                historical_manifestation=data.get('historical_evidence', '')
            )
            db.session.add(new_matter)
            db.session.commit()
            return {"status": "success", "id": new_matter.id}
            
    return render_template('active/matter.html')

@active_bp.route('/api/prep/evaluate', methods=['POST'])
def api_prep_evaluate():
    """
    Accepts a complex JSON payload representing a full WUDC argument structure,
    saves it to the database, and directly triggers the AI Coach Evaluator service.
    """
    data = request.get_json()
    if not data:
        return {"error": "No JSON payload provided."}, 400
        
    try:
        from extensions import db
        from models import PrepSession, Argument, Mechanism, Weighing, Rebuttal
        from services.ai_coach import generate_wudc_ai_feedback
        
        # 1. Create Prep Session parent
        session = PrepSession(motion=data.get('motion_text', 'Unknown Motion'))
        db.session.add(session)
        db.session.flush() # Get session.id
        
        # 2. Create Core Argument
        arg_data = data.get('argument', {})
        new_arg = Argument(
            prep_session_id=session.id,
            label=arg_data.get('label', 'Unnamed Argument'),
            characterization=arg_data.get('characterization', 'Missing Context'),
            problem_root=arg_data.get('problem_root', 'Missing Problem'),
            impact_description=arg_data.get('impact_description', 'Missing Impact')
        )
        db.session.add(new_arg)
        db.session.flush() # Get new_arg.id
        
        # 3. Attach Mechanisms
        for m in data.get('mechanisms', []):
            db.session.add(Mechanism(
                argument_id=new_arg.id,
                layer_sequence=m.get('layer_sequence', 1),
                mechanism_type=m.get('mechanism_type', 'General'),
                explanation=m.get('explanation', '')
            ))
            
        # 4. Attach Weighing Layers
        for w in data.get('weighing', []):
            db.session.add(Weighing(
                argument_id=new_arg.id,
                metric_type=w.get('metric_type', 'Scale'),
                target_opposition_case=w.get('target', 'General Opposition'),
                explanation=w.get('explanation', '')
            ))
            
        # 5. Attach Engagement / Rebuttals
        for r in data.get('rebuttals', []):
            db.session.add(Rebuttal(
                argument_id=new_arg.id,
                target_team=r.get('target_team', 'Opp'),
                charitable_reading=r.get('charitable_reading', ''),
                refutation=r.get('refutation', ''),
                is_mitigation=r.get('is_mitigation', True)
            ))
            
        db.session.commit()
        
        # 6. Execute AI Evaluator Service
        feedback_response = generate_wudc_ai_feedback(new_arg.id)
        
        return feedback_response, 200
        
    except Exception as e:
        db.session.rollback()
        print(f"Error evaluating argument: {str(e)}")
        return {"error": str(e)}, 500

@active_bp.route('/api/evidence/search', methods=['POST'])
def api_evidence_search():
    """
    Accepts a search query, runs live web scraping via DuckDuckGo,
    and returns LLM-synthesized Evidence Cards.
    """
    data = request.get_json()
    if not data or 'query' not in data:
        return {"error": "No search query provided in JSON payload."}, 400
        
    query = data['query']
    
    from services.evidence_retriever import generate_evidence_cards
    result = generate_evidence_cards(query)
    
    if "error" in result:
        return {"error": result["error"]}, 500
        
    return result, 200
