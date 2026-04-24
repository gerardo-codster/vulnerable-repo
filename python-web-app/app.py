"""Vulnerable Flask web app for Aikido security demo."""
import os
import sqlite3
import subprocess
import pickle
import base64

from flask import Flask, request, render_template_string, redirect, session, jsonify

app = Flask(__name__)
app.secret_key = "super-secret-key-do-not-use-in-production"  # SAST: hardcoded secret

# ── Hardcoded credentials (Secrets detection) ──────────────────────────
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
DATABASE_PASSWORD = "admin123!"
STRIPE_SECRET_KEY = "sk_live_4eC39HqLyjWDarjtT1zdp7dc"

DB_PATH = "app.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, email TEXT, password TEXT, role TEXT)")
    conn.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin@example.com', 'admin123', 'admin')")
    conn.execute("INSERT OR IGNORE INTO users VALUES (2, 'user1', 'user1@example.com', 'password', 'user')")
    conn.commit()
    conn.close()


# ── SAST: SQL Injection ────────────────────────────────────────────────
@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    conn = sqlite3.connect(DB_PATH)
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    user = conn.execute(query).fetchone()
    conn.close()
    if user:
        session["user"] = user[1]
        session["role"] = user[4]
        return redirect("/dashboard")
    return "Invalid credentials", 401


@app.route("/user")
def get_user():
    user_id = request.args.get("id")
    conn = sqlite3.connect(DB_PATH)
    result = conn.execute(f"SELECT username, email FROM users WHERE id = {user_id}").fetchone()
    conn.close()
    return jsonify(result) if result else ("Not found", 404)


# ── SAST: XSS (Reflected) ─────────────────────────────────────────────
@app.route("/search")
def search():
    q = request.args.get("q", "")
    return render_template_string(f"<h1>Results for: {q}</h1><p>No results found.</p>")


# ── SAST: Command Injection ────────────────────────────────────────────
@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    output = subprocess.check_output(f"ping -c 1 {host}", shell=True, text=True)
    return f"<pre>{output}</pre>"


# ── SAST: Path Traversal ──────────────────────────────────────────────
@app.route("/file")
def read_file():
    filename = request.args.get("name", "")
    with open(os.path.join("/tmp/uploads", filename)) as f:
        return f.read()


# ── SAST: Insecure Deserialization ─────────────────────────────────────
@app.route("/load", methods=["POST"])
def load_object():
    data = request.form.get("data", "")
    obj = pickle.loads(base64.b64decode(data))
    return str(obj)


# ── DAST: Sensitive endpoint without authentication ────────────────────
@app.route("/admin/users")
def admin_list_users():
    conn = sqlite3.connect(DB_PATH)
    users = conn.execute("SELECT id, username, email, role FROM users").fetchall()
    conn.close()
    return jsonify(users)


@app.route("/admin/delete", methods=["DELETE"])
def admin_delete_all():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM users")
    conn.commit()
    conn.close()
    return "All users deleted"


# ── DAST: Environment/debug info leak ─────────────────────────────────
@app.route("/debug")
def debug_info():
    return jsonify({
        "env": dict(os.environ),
        "db_password": DATABASE_PASSWORD,
        "aws_key": AWS_SECRET_ACCESS_KEY,
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    return render_template_string("""
    <h1>Vulnerable Web App</h1>
    <p>This app is intentionally vulnerable for security testing.</p>
    <ul>
        <li><a href="/search?q=test">Search (XSS)</a></li>
        <li><a href="/user?id=1">Get User (SQLi)</a></li>
        <li><a href="/ping?host=127.0.0.1">Ping (Command Injection)</a></li>
        <li><a href="/admin/users">Admin Users (No Auth)</a></li>
        <li><a href="/debug">Debug Info (Info Leak)</a></li>
    </ul>
    """)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
