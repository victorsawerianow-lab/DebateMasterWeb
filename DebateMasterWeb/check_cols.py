import sqlite3

def check_db():
    conn = sqlite3.connect('instance/debate_master.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(motion);")
    columns = cursor.fetchall()
    print("Columns in instance/debate_master.db:")
    for col in columns:
        print(col)
    conn.close()

    try:
        conn2 = sqlite3.connect('debate_master.db')
        cursor2 = conn2.cursor()
        cursor2.execute("PRAGMA table_info(motion);")
        columns2 = cursor2.fetchall()
        print("\nColumns in debate_master.db (root):")
        for col in columns2:
            print(col)
        conn2.close()
    except sqlite3.OperationalError:
        print("\nNo debate_master.db in root.")

if __name__ == '__main__':
    check_db()
