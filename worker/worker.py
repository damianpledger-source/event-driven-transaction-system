import redis
import psycopg2
import uuid
import time

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

conn = psycopg2.connect(
    host="localhost",
    database="postgres",
    user="postgres",
    password="postgres"
)
conn.autocommit = True
cur = conn.cursor()

GROUP = "transaction_group"
CONSUMER = "worker_1"

try:
    r.xgroup_create("transactions", GROUP, id="0", mkstream=True)
except:
    pass

while True:
    print("Worker started. Waiting for messages...")
    messages = r.xreadgroup(
        GROUP,
        CONSUMER,
        {"transactions": ">"},
        count=1,
        block=5000
    )

    if not messages:
        continue

    for _, msgs in messages:
        for msg_id, data in msgs:
            try:
                cur.execute(
                    """
                    INSERT INTO transactions (id, idempotency_key, amount, currency, status)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        str(uuid.uuid4()),
                        data["idempotency_key"],
                        data["amount"],
                        data["currency"],
                        "PROCESSED"
                    )
                )
                r.xack("transactions", GROUP, msg_id)
            except Exception as e:
                print("error:", e)
                time.sleep(1)
