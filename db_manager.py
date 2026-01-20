import sqlite3
import os

class DBManager:
    def __init__(self):
        self.db_name = "chatbot.db"
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_name, check_same_thread=False)

    def _init_db(self):
        """Ensures the required tables exist."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS credentials (
                    username TEXT PRIMARY KEY,
                    password TEXT
                )
            """)
            # Online users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS onlineusers (
                    Username TEXT PRIMARY KEY,
                    Password TEXT
                )
            """)
            # Todo table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    task TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Seed default user
            cursor.execute("SELECT * FROM credentials WHERE username = 'test'")
            if not cursor.fetchone():
                cursor.execute("INSERT INTO credentials (username, password) VALUES ('test', 'test')")
                print("Created default user 'test' with password 'test'")
                
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"DB Init Error: {e}")

    def verify_user(self, username, password):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT password FROM credentials WHERE username = ?", (username,))
            result = cursor.fetchone()
            conn.close()
            
            if result and result[0] == password:
                return True
            return False
        except Exception as e:
            print(f"Verify Error: {e}")
            return False

    def set_user_online(self, username):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO onlineusers (Username, Password) VALUES (?, '')", (username,))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Set Online Error: {e}")

    def set_user_offline(self, username):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM onlineusers WHERE Username = ?", (username,))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Set Offline Error: {e}")

    def add_todo(self, username, task):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO todos (username, task) VALUES (?, ?)", (username, task))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Add Todo Error: {e}")
            return False

    def get_todos(self, username):
        try:
            conn = self._get_connection()
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, task, status FROM todos WHERE username = ?", (username,))
            todos = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return todos
        except Exception as e:
            print(f"Get Todos Error: {e}")
            return []
            
    def complete_todo(self, username, todo_id):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE todos SET status = 'completed' WHERE id = ? AND username = ?", (todo_id, username))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Complete Todo Error: {e}")
            return False
