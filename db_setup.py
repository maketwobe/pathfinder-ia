import sqlite3


def setup_db(db_path='logs/conversations.db'):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interactions (
                interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                interaction_timestamp TEXT,
                interaction_user_query TEXT,
                interaction_agent_response TEXT,
                interaction_source TEXT
            )
        ''')
        conn.commit()
        print(f"Database and table setup complete at {db_path}.")
    except Exception as e:
        print(f"Error setting up database: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    setup_db()
