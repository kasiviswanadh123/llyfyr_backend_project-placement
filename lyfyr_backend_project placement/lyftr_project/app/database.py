import sqlite3
import os
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///app.db")

def get_conn():
    db_path = DATABASE_URL.replace("sqlite:///", "")
    return sqlite3.connect(db_path)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            message_id TEXT PRIMARY KEY,
            from_msisdn TEXT NOT NULL,
            to_msisdn TEXT NOT NULL,
            ts TEXT NOT NULL,
            text TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def insert_message(msg: dict):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO messages
            (message_id, from_msisdn, to_msisdn, ts, text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            msg["message_id"],
            msg["from"],
            msg["to"],
            msg["ts"],
            msg["text"],
            datetime.utcnow().isoformat() + "Z"
        ))
        conn.commit()
        return "created"
    except sqlite3.IntegrityError:
        return "duplicate"
    finally:
        conn.close()

def list_messages(limit, offset, from_filter, since, q):
    conn = get_conn()
    cur = conn.cursor()

    query = "SELECT message_id, from_msisdn, to_msisdn, ts, text FROM messages WHERE 1=1"
    params = []

    if from_filter:
        query += " AND from_msisdn = ?"
        params.append(from_filter)

    if since:
        query += " AND ts >= ?"
        params.append(since)

    if q:
        query += " AND LOWER(text) LIKE ?"
        params.append(f"%{q.lower()}%")

    total = cur.execute(
        f"SELECT COUNT(*) FROM ({query})",
        params
    ).fetchone()[0]

    query += " ORDER BY ts ASC, message_id ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = cur.execute(query, params).fetchall()
    conn.close()

    data = [
        {
            "message_id": r[0],
            "from": r[1],
            "to": r[2],
            "ts": r[3],
            "text": r[4]
        }
        for r in rows
    ]

    return data, total

def stats():
    conn = get_conn()
    cur = conn.cursor()

    total = cur.execute("SELECT COUNT(*) FROM messages").fetchone()[0]

    senders = cur.execute("""
        SELECT from_msisdn, COUNT(*)
        FROM messages
        GROUP BY from_msisdn
        ORDER BY COUNT(*) DESC
        LIMIT 10
    """).fetchall()

    first_ts = cur.execute("SELECT MIN(ts) FROM messages").fetchone()[0]
    last_ts = cur.execute("SELECT MAX(ts) FROM messages").fetchone()[0]

    conn.close()

    return {
        "total_messages": total,
        "senders_count": len(senders),
        "messages_per_sender": [
            {"from": s[0], "count": s[1]} for s in senders
        ],
        "first_message_ts": first_ts,
        "last_message_ts": last_ts
    }
