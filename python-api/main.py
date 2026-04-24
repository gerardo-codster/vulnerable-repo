"""Vulnerable FastAPI API for Aikido security demo."""
import jwt
import yaml
import requests
import xml.etree.ElementTree as ET
from fastapi import FastAPI, Request, Header
from pydantic import BaseModel

app = FastAPI(title="Vulnerable API", debug=True)

# ── Hardcoded secret ───────────────────────────────────────────────────
JWT_SECRET = "my-jwt-secret-key-12345"
API_KEY = "ak_live_abc123def456ghi789"


class UserPayload(BaseModel):
    username: str
    role: str = "user"


# ── SAST: Insecure JWT — no algorithm verification ────────────────────
@app.post("/token")
def create_token(payload: UserPayload):
    token = jwt.encode({"sub": payload.username, "role": payload.role}, JWT_SECRET, algorithm="HS256")
    return {"token": token}


@app.get("/protected")
def protected(authorization: str = Header("")):
    try:
        data = jwt.decode(authorization, JWT_SECRET, algorithms=["HS256", "none"])
        return {"user": data}
    except jwt.InvalidTokenError:
        return {"error": "invalid token"}, 401


# ── SAST: SSRF — user-controlled URL fetch ────────────────────────────
@app.get("/fetch")
def fetch_url(url: str):
    resp = requests.get(url, timeout=10)
    return {"status": resp.status_code, "body": resp.text[:500]}


# ── SAST: XXE via unsafe XML parsing ──────────────────────────────────
@app.post("/parse-xml")
async def parse_xml(request: Request):
    body = await request.body()
    root = ET.fromstring(body)
    return {"tag": root.tag, "text": root.text}


# ── SAST: Unsafe YAML load ────────────────────────────────────────────
@app.post("/parse-config")
async def parse_config(request: Request):
    body = await request.body()
    config = yaml.load(body, Loader=yaml.Loader)
    return {"config": str(config)}


# ── SAST: Mass assignment ─────────────────────────────────────────────
USERS_DB = {"admin": {"username": "admin", "role": "admin", "email": "admin@co.com"}}


@app.put("/user/{username}")
async def update_user(username: str, request: Request):
    data = await request.json()
    if username in USERS_DB:
        USERS_DB[username].update(data)  # allows overwriting role
        return USERS_DB[username]
    return {"error": "not found"}, 404


@app.get("/health")
def health():
    return {"status": "ok"}
