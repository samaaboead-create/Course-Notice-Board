import os
from datetime import datetime, timedelta, timezone

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-for-local-development")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "login_monitor")
DB_USER = os.getenv("DB_USER", "monitor_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "monitor_pass")
FAILURE_THRESHOLD = 3
WINDOW_MINUTES = 10


def get_connection():
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
        user=DB_USER, password=DB_PASSWORD, connect_timeout=3
    )


def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS login_attempts (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(80) NOT NULL,
                    source_ip VARCHAR(45) NOT NULL,
                    status VARCHAR(10) NOT NULL CHECK (status IN ('SUCCESS', 'FAILED')),
                    attempted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_login_attempts_time
                ON login_attempts (attempted_at DESC);
            """)


def get_dashboard_data():
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT
                    COUNT(*) AS total,
                    COUNT(*) FILTER (WHERE status = 'SUCCESS') AS successful,
                    COUNT(*) FILTER (WHERE status = 'FAILED') AS failed
                FROM login_attempts;
            """)
            stats = cur.fetchone()

            cur.execute("""
                SELECT username, source_ip, COUNT(*) AS failures,
                       MAX(attempted_at) AS last_attempt
                FROM login_attempts
                WHERE status = 'FAILED'
                  AND attempted_at >= NOW() - INTERVAL '10 minutes'
                GROUP BY username, source_ip
                HAVING COUNT(*) >= %s
                ORDER BY failures DESC, last_attempt DESC;
            """, (FAILURE_THRESHOLD,))
            alerts = cur.fetchall()

            cur.execute("""
                SELECT id, username, source_ip, status, attempted_at
                FROM login_attempts
                ORDER BY attempted_at DESC
                LIMIT 50;
            """)
            attempts = cur.fetchall()

    return stats, alerts, attempts


@app.route("/")
def index():
    try:
        stats, alerts, attempts = get_dashboard_data()
        return render_template("index.html", stats=stats, alerts=alerts, attempts=attempts)
    except psycopg2.OperationalError:
        return (
            "Database is not available yet. Check PostgreSQL settings and try again.",
            503
        )


@app.post("/simulate")
def simulate_attempt():
    username = request.form.get("username", "").strip()
    source_ip = request.form.get("source_ip", "").strip()
    status = request.form.get("status", "").strip().upper()

    if not username or not source_ip or status not in {"SUCCESS", "FAILED"}:
        flash("Enter a username, source IP, and valid status.", "error")
        return redirect(url_for("index"))

    if len(username) > 80 or len(source_ip) > 45:
        flash("Username or source IP is too long.", "error")
        return redirect(url_for("index"))

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO login_attempts (username, source_ip, status)
                    VALUES (%s, %s, %s);
                """, (username, source_ip, status))
        flash("Demo login attempt recorded.", "success")
    except psycopg2.OperationalError:
        flash("Database connection failed. Check that PostgreSQL is running.", "error")

    return redirect(url_for("index"))


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
        return {"status": "ok", "database": "connected"}, 200
    except psycopg2.Error:
        return {"status": "error", "database": "unavailable"}, 503


if __name__ == "__main__":
    try:
        init_db()
    except psycopg2.OperationalError as exc:
        raise SystemExit(f"Cannot connect to PostgreSQL: {exc}")
    app.run(host="0.0.0.0", port=5000, debug=False)
