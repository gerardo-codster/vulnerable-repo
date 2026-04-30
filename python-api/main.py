"""Vulnerable FastAPI API for Aikido security demo."""
import os
import sqlite3
import subprocess

import jwt
import yaml
import requests
import xml.etree.ElementTree as ET
from fastapi import FastAPI, Query, Request, Header
from pydantic import BaseModel

app = FastAPI(
    title="Vulnerable Demo API",
    description="Intentionally vulnerable API for Aikido DAST security testing. DO NOT use in production.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Hardcoded secrets ──────────────────────────────────────────────────
JWT_SECRET = "my-jwt-secret-key-12345"
API_KEY = "ak_live_abc123def456ghi789"
DB_PATH = "/tmp/demo.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, email TEXT, role TEXT)")
    conn.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin@demo.com', 'admin')")
    conn.execute("INSERT OR IGNORE INTO users VALUES (2, 'user1', 'user1@demo.com', 'user')")
    conn.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price REAL)")
    conn.execute("INSERT OR IGNORE INTO products VALUES (1, 'Widget', 9.99)")
    conn.execute("INSERT OR IGNORE INTO products VALUES (2, 'Gadget', 19.99)")
    conn.commit()
    conn.close()


@app.on_event("startup")
def startup():
    init_db()
    from payments import init_payments_db
    init_payments_db()


from payments import router as payments_router
app.include_router(payments_router)


# ── SQL Injection endpoints ────────────────────────────────────────────
@app.get("/users", tags=["users"], summary="Search users by name")
def search_users(q: str = Query(..., description="Username to search")):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(f"SELECT id, username, email, role FROM users WHERE username LIKE '%{q}%'").fetchall()
    conn.close()
    return [{"id": r[0], "username": r[1], "email": r[2], "role": r[3]} for r in rows]


@app.get("/users/{user_id}", tags=["users"], summary="Get user by ID")
def get_user(user_id: str):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(f"SELECT id, username, email, role FROM users WHERE id = {user_id}").fetchone()
    conn.close()
    if row:
        return {"id": row[0], "username": row[1], "email": row[2], "role": row[3]}
    return {"error": "not found"}


@app.get("/products", tags=["products"], summary="Search products")
def search_products(name: str = Query("", description="Product name filter")):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(f"SELECT id, name, price FROM products WHERE name LIKE '%{name}%'").fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "price": r[2]} for r in rows]


# ── Command Injection ──────────────────────────────────────────────────
@app.get("/ping", tags=["utils"], summary="Ping a host")
def ping(host: str = Query(..., description="Hostname or IP to ping")):
    output = subprocess.check_output(f"ping -c 1 {host}", shell=True, text=True, timeout=5)
    return {"output": output}


# ── SSRF ───────────────────────────────────────────────────────────────
@app.get("/fetch", tags=["utils"], summary="Fetch a URL")
def fetch_url(url: str = Query(..., description="URL to fetch")):
    resp = requests.get(url, timeout=10)
    return {"status": resp.status_code, "body": resp.text[:500]}


# ── Path Traversal ─────────────────────────────────────────────────────
@app.get("/file", tags=["utils"], summary="Read a file")
def read_file(name: str = Query(..., description="Filename to read")):
    with open(os.path.join("/tmp/uploads", name)) as f:
        return {"content": f.read()}


# ── XXE via unsafe XML parsing ─────────────────────────────────────────
@app.post("/parse-xml", tags=["parsers"], summary="Parse XML content")
async def parse_xml(request: Request):
    body = await request.body()
    root = ET.fromstring(body)
    return {"tag": root.tag, "text": root.text}


# ── Unsafe YAML load ──────────────────────────────────────────────────
@app.post("/parse-config", tags=["parsers"], summary="Parse YAML config")
async def parse_config(request: Request):
    body = await request.body()
    config = yaml.load(body, Loader=yaml.Loader)
    return {"config": str(config)}


# ── Insecure JWT ───────────────────────────────────────────────────────
class UserPayload(BaseModel):
    username: str
    role: str = "user"


@app.post("/token", tags=["auth"], summary="Create JWT token")
def create_token(payload: UserPayload):
    token = jwt.encode({"sub": payload.username, "role": payload.role}, JWT_SECRET, algorithm="HS256")
    return {"token": token}


@app.get("/protected", tags=["auth"], summary="Access protected resource")
def protected(authorization: str = Header("")):
    try:
        data = jwt.decode(authorization, JWT_SECRET, algorithms=["HS256", "none"])
        return {"user": data}
    except jwt.InvalidTokenError:
        return {"error": "invalid token"}


# ── Mass assignment ────────────────────────────────────────────────────
@app.put("/users/{username}", tags=["users"], summary="Update user profile")
async def update_user(username: str, request: Request):
    data = await request.json()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(f"SELECT username FROM users WHERE username = '{username}'").fetchone()
    if not row:
        conn.close()
        return {"error": "not found"}
    for key, val in data.items():
        conn.execute(f"UPDATE users SET {key} = '{val}' WHERE username = '{username}'")
    conn.commit()
    conn.close()
    return {"updated": username, "fields": data}


# ── Admin without auth ─────────────────────────────────────────────────
@app.get("/admin/users", tags=["admin"], summary="List all users (no auth)")
def admin_list_users():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT id, username, email, role FROM users").fetchall()
    conn.close()
    return [{"id": r[0], "username": r[1], "email": r[2], "role": r[3]} for r in rows]


@app.delete("/admin/users", tags=["admin"], summary="Delete all users (no auth)")
def admin_delete_all():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM users")
    conn.commit()
    conn.close()
    init_db()  # re-seed so the app keeps working
    return {"deleted": True}


# ── Debug info leak ────────────────────────────────────────────────────
@app.get("/debug", tags=["admin"], summary="Debug info (leaks secrets)")
def debug_info():
    return {
        "jwt_secret": JWT_SECRET,
        "api_key": API_KEY,
        "env": dict(os.environ),
    }


@app.get("/health", tags=["utils"], summary="Health check")
def health():
    return {"status": "ok"}
