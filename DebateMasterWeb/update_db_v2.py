import sqlite3

def upgrade_db_v2():
    conn = sqlite3.connect('instance/debate_master.db')
    cursor = conn.cursor()
    
    columns = [
        ("round_number", "INTEGER"),
        ("opponent_1", "VARCHAR(100)"),
        ("opponent_2", "VARCHAR(100)"),
        ("opponent_3", "VARCHAR(100)")
    ]

    for col_name, col_type in columns:
        try:
            cursor.execute(f"ALTER TABLE debate_round ADD COLUMN {col_name} {col_type}")
            print(f"Added column {col_name}.")
        except sqlite3.OperationalError as e:
            print(f"Skipping {col_name}: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    upgrade_db_v2()
