from app import create_app
from flask import request

app = create_app()

with app.test_request_context('/motions/generate?count=1&start_year=2000&end_year=2026'):
    from active_mode.routes import generate_motion
    try:
        response = generate_motion()
        print("Success!")
        print(response)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
