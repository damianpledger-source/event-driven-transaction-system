from fastapi import FastAPI
from pydantic import BaseModel
import redis
import uuid

app = FastAPI()

r = redis.Redis(host="redis", port=6379, decode_responses=True)

class Transaction(BaseModel):
    amount: float
    currency: str
    idempotency_key: str

@app.post("/transactions")
def create_transaction(tx: Transaction):
    event = {
        "event_id": str(uuid.uuid4()),
        "amount": tx.amount,
        "currency": tx.currency,
        "idempotency_key": tx.idempotency_key,
    }

    r.xadd("transactions", event)
    return {"status": "accepted"}
