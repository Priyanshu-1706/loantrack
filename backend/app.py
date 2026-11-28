import logging
import os
import socket
import threading
import time

from flask import Flask, jsonify, request
from psycopg2.pool import ThreadedConnectionPool

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("loantrack")

app = Flask(__name__)
POD_NAME = os.getenv("HOSTNAME", socket.gethostname())

DB_CONFIG = dict(
    host=os.environ["POSTGRES_HOST"],
    port=os.getenv("POSTGRES_PORT", "5432"),
    dbname=os.environ["POSTGRES_DB"],
    user=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    connect_timeout=3,
)

pool = None  # set by background thread once the DB is reachable


def connect_with_retry():
    """Create the connection pool, retrying with exponential backoff (1s..30s)."""
    global pool
    attempt, delay = 0, 1
    while True:
        attempt += 1
        try:
            pool = ThreadedConnectionPool(minconn=1, maxconn=5, **DB_CONFIG)
            log.info("database connected on attempt %d, pool ready", attempt)
            return
        except Exception as exc:
            log.warning("db not ready (attempt %d): %s | retrying in %ds",
                        attempt, str(exc).strip().splitlines()[0], delay)
            time.sleep(delay)
            delay = min(delay * 2, 30)


# Do not block startup: the process stays alive (/healthz OK) while DB is down.
threading.Thread(target=connect_with_retry, daemon=True).start()


def run_query(sql, params=None, fetch=True):
    if pool is None:
        raise RuntimeError("database pool not ready")
    conn = pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall() if fetch else None
        conn.commit()
        return rows
    except Exception:
        if not conn.closed:
            conn.rollback()
        raise
    finally:
        # closed connections (e.g. DB restarted) are discarded by the pool
        pool.putconn(conn)


COLS = ["id", "borrower_name", "loan_amount", "property_city", "status", "created_at"]


def to_dict(row):
    d = dict(zip(COLS, row))
    d["loan_amount"] = float(d["loan_amount"])
    d["created_at"] = d["created_at"].isoformat()
    return d


@app.get("/healthz")
def healthz():
    # liveness: process is alive. Must NOT touch the database.
    return jsonify(status="ok", pod=POD_NAME)


@app.get("/readyz")
def readyz():
    # readiness: can we serve traffic, i.e. is the DB reachable?
    try:
        run_query("SELECT 1")
        return jsonify(status="ready", pod=POD_NAME)
    except Exception as exc:
        log.warning("readyz failed: %s", exc)
        return jsonify(status="not ready", pod=POD_NAME), 503


@app.get("/loans")
def list_loans():
    try:
        rows = run_query(f"SELECT {', '.join(COLS)} FROM loans ORDER BY id DESC")
    except Exception:
        log.exception("list_loans failed")
        return jsonify(error="database unavailable", served_by=POD_NAME), 503
    return jsonify(served_by=POD_NAME, loans=[to_dict(r) for r in rows])


@app.post("/loans")
def create_loan():
    data = request.get_json(silent=True) or {}
    name = (data.get("borrower_name") or "").strip()
    try:
        amount = float(data.get("loan_amount"))
    except (TypeError, ValueError):
        amount = 0
    if not name or amount <= 0:
        return jsonify(error="borrower_name and positive loan_amount required"), 400
    try:
        rows = run_query(
            f"INSERT INTO loans (borrower_name, loan_amount, property_city) "
            f"VALUES (%s, %s, %s) RETURNING {', '.join(COLS)}",
            (name, amount, (data.get("property_city") or "").strip() or None),
        )
    except Exception:
        log.exception("create_loan failed")
        return jsonify(error="database unavailable", served_by=POD_NAME), 503
    return jsonify(served_by=POD_NAME, loan=to_dict(rows[0])), 201
