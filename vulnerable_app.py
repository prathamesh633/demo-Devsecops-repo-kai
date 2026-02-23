from flask import Flask, request, jsonify
import sqlite3
import logging

app = Flask(__name__)

# Set up simple logging
logging.basicConfig(level=logging.INFO)

# Intentional Flaw 1: Hardcoded Secrets
# A database password, API key, or JWT secret is hardcoded directly into the source code
JWT_SECRET = "super_secret_key_12345"
DB_PASSWORD = "my-secure-db-password"

def get_db_connection():
    conn = sqlite3.connect('example.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    # Intentional Flaw 2: Insecure Logging
    # Sensitive information (passwords) being logged in plain text
    logging.info(f"Attempting login for user: {username} with password: {password}")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Intentional Flaw 3: Weak Validation / SQL Injection
    # User input is directly concatenated into the SQL query without parameterization or validation
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    
    try:
        user = cursor.execute(query).fetchone()
        
        if user:
            return jsonify({"status": "success", "message": "Logged in successfully", "token": JWT_SECRET})
        else:
            return jsonify({"status": "error", "message": "Invalid credentials"}), 401
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    # Initialize a dummy database for testing
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    conn.execute('''INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'admin', 'admin123')''')
    conn.commit()
    conn.close()
    
    app.run(debug=True, port=5000)
# Trigger
API_KEY = 'secret123'
