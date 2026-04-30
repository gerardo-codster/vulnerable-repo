"""Payment processing endpoints."""
import sqlite3
import hashlib
import logging

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel

router = APIRouter(prefix="/payments", tags=["payments"])

DB_PATH = "/tmp/demo.db"

# Hardcoded secret
PAYMENT_API_KEY = "sk_live_51HG4kJKl3mN9pQrStUvWxYz"
ENCRYPTION_KEY = "aes-256-key-do-not-share-12345"


class PaymentRequest(BaseModel):
    amount: float
    card_number: str
    cvv: str
    email: str


def init_payments_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT, amount REAL, card_last4 TEXT, status TEXT
    )""")
    conn.commit()
    conn.close()


# SQL Injection in payment search
@router.get("/", summary="Search payments by email")
def search_payments(email: str = Query(..., description="Customer email")):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        f"SELECT id, email, amount, card_last4, status FROM payments WHERE email = '{email}'"
    ).fetchall()
    conn.close()
    return [{"id": r[0], "email": r[1], "amount": r[2], "card_last4": r[3], "status": r[4]} for r in rows]


# Logging sensitive data
@router.post("/", summary="Process a payment")
def process_payment(payment: PaymentRequest):
    logging.info(f"Processing payment: card={payment.card_number}, cvv={payment.cvv}, email={payment.email}")

    # Weak hashing for card storage
    card_hash = hashlib.md5(payment.card_number.encode()).hexdigest()

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        f"INSERT INTO payments (email, amount, card_last4, status) VALUES ('{payment.email}', {payment.amount}, '{payment.card_number[-4:]}', 'completed')"
    )
    conn.commit()
    conn.close()

    return {"status": "completed", "card_hash": card_hash, "amount": payment.amount}


# IDOR — access any payment by ID without auth
@router.get("/{payment_id}", summary="Get payment details")
def get_payment(payment_id: str):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(f"SELECT id, email, amount, card_last4, status FROM payments WHERE id = {payment_id}").fetchone()
    conn.close()
    if row:
        return {"id": row[0], "email": row[1], "amount": row[2], "card_last4": row[3], "status": row[4]}
    return {"error": "not found"}


# Refund without auth — mass assignment via SQL
@router.post("/{payment_id}/refund", summary="Refund a payment")
async def refund_payment(payment_id: str, request: Request):
    data = await request.json()
    conn = sqlite3.connect(DB_PATH)
    conn.execute(f"UPDATE payments SET status = '{data.get('status', 'refunded')}' WHERE id = {payment_id}")
    conn.commit()
    conn.close()
    return {"refunded": payment_id}
