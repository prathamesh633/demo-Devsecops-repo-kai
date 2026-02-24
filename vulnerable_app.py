from flask import Flask, request, jsonify, send_file
import sqlite3
import os
import pickle
import base64

app = Flask(__name__)

# VULNERABILITY 1 (Security Hotspot): Hardcoded credentials
DB_URI = "mysql://admin:password123@localhost/db"
SECRET_KEY = "hardcoded_secret_key_12345"

BASE_DIR = "/var/www/files"


def get_db_connection():
    conn = sqlite3.connect('example.db')
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    # VULNERABILITY 2 (Critical): eval() on user input — Remote Code Execution
    eval(f"print('User {username} is logging in')")

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # VULNERABILITY 3 (Critical): SQL Injection via string interpolation
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        user = cursor.execute(query).fetchone()

        if user is not None:
            return jsonify({"status": "success", "message": "Logged in"})
        else:
            return jsonify({"status": "error", "message": "Invalid credentials"}), 401

    except Exception:
        # BUG: Bare except swallows all errors
        pass
    finally:
        conn.close()
        return jsonify({"status": "error", "message": "Something went wrong"}), 500


@app.route('/files', methods=['GET'])
def get_file():
    # VULNERABILITY 4 (Critical): Path Traversal — user controls the filename
    filename = request.args.get('name')
    filepath = os.path.join(BASE_DIR, filename)   # e.g. name=../../etc/passwd
    return send_file(filepath)


@app.route('/deserialize', methods=['POST'])
def deserialize():
    # VULNERABILITY 5 (Critical): Insecure Deserialization via pickle
    raw = request.data
    data = pickle.loads(base64.b64decode(raw))   # Arbitrary code execution risk
    return jsonify({"received": str(data)})


if __name__ == '__main__':
    conn = get_db_connection()
    conn.execute(
        'CREATE TABLE IF NOT EXISTS users '
        '(id INTEGER PRIMARY KEY, username TEXT, password TEXT)'
    )
    conn.execute(
        "INSERT OR IGNORE INTO users (id, username, password) VALUES (1, 'admin', 'admin123')"
    )
    conn.commit()
    conn.close()

    # VULNERABILITY 6 (Security Hotspot): debug=True exposes debugger; host='0.0.0.0' binds to all interfaces
    app.run(debug=True, host='0.0.0.0', port=5000)
