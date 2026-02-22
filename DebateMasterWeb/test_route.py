import sys
from app import create_app
app = create_app()
with app.app_context():
    client = app.test_client()
    response = client.get('/motions')
    if response.status_code == 200:
        print("Success: /motions returned 200")
    else:
        print(f"Error: /motions returned {response.status_code}")
        print(response.data)
