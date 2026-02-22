import sqlite3

def upgrade_db():
    conn = sqlite3.connect('instance/debate_master.db')
    cursor = conn.cursor()
    
    try:
        # Add columns to debate_round
        cursor.execute("ALTER TABLE debate_round ADD COLUMN language VARCHAR(50)")
        cursor.execute("ALTER TABLE debate_round ADD COLUMN motion_type VARCHAR(50)")
        cursor.execute("ALTER TABLE debate_round ADD COLUMN general_notes TEXT")
        print("Updated debate_round table.")
    except sqlite3.OperationalError as e:
        print(f"Skipping debate_round update: {e}")

    try:
        # Add columns to judging_session
        cursor.execute("ALTER TABLE judging_session ADD COLUMN competition_type VARCHAR(100)")
        print("Updated judging_session table.")
    except sqlite3.OperationalError as e:
        print(f"Skipping judging_session update: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    upgrade_db()
