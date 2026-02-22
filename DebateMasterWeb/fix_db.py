import sqlite3
import os

db_path = 'instance/debate_master.db'
if not os.path.exists(db_path):
    print(f"DB not found at {db_path}")
    exit()

conn = sqlite3.connect(db_path)
cur = conn.cursor()

try:
    schema = cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='motion'").fetchone()[0]
    print("CURRENT SCHEMA:\n", schema)
except Exception as e:
    print("Error fetching schema:", e)

try:
    cur.execute("ALTER TABLE motion ADD COLUMN competition VARCHAR(100)")
    conn.commit()
    print("\nADDED 'competition' COLUMN SUCCESSFULLY.")
except sqlite3.OperationalError as e:
    print("\nOperationalError adding column:", e)
    
conn.close()
