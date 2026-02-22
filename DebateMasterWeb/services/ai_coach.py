import json
from models import Argument, Mechanism, Weighing, Rebuttal
from extensions import db

def generate_wudc_ai_feedback(argument_id, llm_client=None):
    """
    FEATURE 3: The WUDC AI Coach.
    Compiles the database entities into a strict evaluation prompt for the AI.
    """
    argument = Argument.query.get(argument_id)
    if not argument:
        return {"error": "Argument not found."}
    
    # 1. Compile Mechanisms
    mech_text = "\n".join([f"Layer {m.layer_sequence} ({m.mechanism_type}): {m.explanation}" for m in argument.mechanisms])
    
    # 2. Compile Weighing
    weighing_text = "\n".join([f"Metric: {w.metric_type} vs {w.target_opposition_case} -> {w.explanation}" for w in argument.weighing_metrics])
    
    # 3. Compile Rebuttals
    rebuttal_text = "\n".join([f"vs {r.target_team} (Charitable view: {r.charitable_reading}) -> Refutation: {r.refutation} | Mitigation only? {r.is_mitigation}" for r in argument.rebuttals])

    # 4. Fetch Live Data for Fact-Checking
    from services.evidence_retriever import fetch_live_matter_context
    motion_text = argument.prep_session.motion if argument.prep_session and argument.prep_session.motion else ""
    search_query = f"debate topic {motion_text} {argument.label} news statistics facts"
    live_context = fetch_live_matter_context(search_query)

    # 5. Construct the Cognitive Prompt
    system_prompt = f"""
    You are an elite World Universities Debating Championship (WUDC) Chief Adjudicator.
    You assess cases strictly via the 'Ordinary Intelligent Voter' standard. 
    You do NOT fill in logical gaps for the debater. You punish assertions heavily.
    
    === ADVANCED WUDC JUDGING PROTOCOLS ===
    1. THE 5-STEP ARGUMENT MODEL: Ensure arguments follow [Claim -> Characterization -> Mechanism -> Impact -> Weighing]. Penalize missing steps.
    2. THE FIAT RULE: In policy motions ("This House would..."), the affirmative team has fiat power. They can assume the policy WILL be enacted. Do NOT penalize them for "political gridlock" or "Congress wouldn't pass this". However, you MUST penalize them if they assume *perfect execution* or *universal popularity* once enacted.
    3. REBUTTAL HIERARCHY: When analyzing rebuttals, prioritize them in this order of effectiveness: 
       (1) Reframe (prove irrelevant), (2) Refute (prove false), (3) Mitigate (prove minimal impact), (4) Trade-off (concede but outweigh).
    4. KNIFING: Closing teams must provide a "novel contribution" (new mechanism, new stakeholder) without contradicting ("knifing") their Opening team.
    =======================================

    You have access to the following LIVE INTERNET DATA to fact-check the debater's claims:
    
    === LIVE FACT-CHECKING CONTEXT ===
    {live_context}
    ==================================

    Task:
    1. Evaluate the debater's mechanisms against the 5-Step Model.
    2. If the debater's characterization or claims contradict the LIVE INTERNET DATA, severely penalize their Plausibility Score for making false assertions.
    3. Review their rebuttals to see if they are using the optimal tactic according to the Rebuttal Hierarchy.
    
    Analyze the provided argument structure and return a JSON object with the following schema:
    {{
        "plausibility_score": <float 0.0 to 1.0>,
        "missing_burdens_of_proof": [<string>, <string>],
        "mechanism_critique": "<string detailing if the links actually bridge the problem to the impact>",
        "weighing_effectiveness": "<string analyzing if the 'even if' comparative is robust>",
        "rebuttal_gaps": "<string identifying if they missed higher-tier rebuttal tactics (Reframe/Refute) and settled for weak Mitigation>",
        "coach_action_item": "<string giving ONE immediate fix to make this argument break-round quality>"
    }}
    """

    user_payload = f"""
    Argument Label: {argument.label}
    Characterization: {argument.characterization}
    Root Problem: {argument.problem_root}
    
    Mechanisms:
    {mech_text if mech_text else "NONE PROVIDED - FLAG AS CRITICAL ERROR"}
    
    Impact: {argument.impact_description}
    
    Weighing:
    {weighing_text if weighing_text else "NONE PROVIDED - ASSIGN LOW SCORE IN COMPARATIVE DEBATE"}
    
    Rebuttal/Engagement:
    {rebuttal_text if rebuttal_text else "NONE PROVIDED - WARN ABOUT LACK OF ENGAGEMENT"}
    """

    try:
        if llm_client is None:
            # Fallback to true Gemini client if none passed but we want to execute
            import os
            from google import genai
            from google.genai import types
            
            # Check if API key is set, otherwise fall back to dummy response
            if not os.environ.get("GEMINI_API_KEY"):
                simulated_response = {
                    "plausibility_score": 0.65,
                    "missing_burdens_of_proof": ["Why the actor actually cares about this in the short term"],
                    "mechanism_critique": "The economic link is asserted rather than proven.",
                    "weighing_effectiveness": "Good attempt at probability, but ignoring the opposing impact's scale.",
                    "rebuttal_gaps": "Opponent will say their mitigation already prices this in.",
                    "coach_action_item": "Add a dedicated mechanism layer explaining the specific timeframe constraint."
                }
                argument.latest_ai_critique = simulated_response
                db.session.commit()
                return {"status": "success", "message": "Simulated feedback generated (No API Key).", "feedback": simulated_response}
                
            llm_client = genai.Client() # Picks up GEMINI_API_KEY from environment

        from google.genai import types
        import pydantic
        
        # Define the exact WUDC response schema using Pydantic for Gemini structured output
        class WUDCFeedback(pydantic.BaseModel):
            plausibility_score: float
            missing_burdens_of_proof: list[str]
            mechanism_critique: str
            weighing_effectiveness: str
            rebuttal_gaps: str
            coach_action_item: str

        response = llm_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=system_prompt + "\n\n" + user_payload,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=WUDCFeedback,
                temperature=0.2 # low temp for strict evaluation
            ),
        )

        result_json = json.loads(response.text)
        argument.latest_ai_critique = result_json
        db.session.commit()
        return {"status": "success", "message": "Feedback generated via Gemini.", "feedback": result_json}
        
    except Exception as e:
        print(f"LLM Error: {str(e)}")
        return {"error": str(e)}
