import ipaddress
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from flask import (Flask, abort, g, redirect, render_template, request, session,
                   url_for)
from werkzeug.security import check_password_hash

DB_PATH = os.environ.get("DB_PATH", "/data/diagnostics.db")
RUNTIME_DIR = os.environ.get("LAB_RUNTIME_DIR", "/run/lab")
AUTHOR = "zayn-910"
BLOCKED_TERMS = ("localhost", "127.0.0.1", "0.0.0.0", "10.", "192.168.", "172.16.", "::1")
DEFAULT_ENDPOINT = "https://partner.meridian-diagnostics.example/inbox"


def _secret_key():
    try:
        with open(os.path.join(RUNTIME_DIR, "secret"), encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return "local-only-secret"


app = Flask(__name__)
app.config["SECRET_KEY"] = _secret_key()
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.after_request
def add_headers(response):
    response.headers["X-Lab-Author"] = AUTHOR
    return response


def csrf_token():
    token = session.get("_csrf")
    if not token:
        token = secrets.token_urlsafe(24)
        session["_csrf"] = token
    return token


app.jinja_env.globals["csrf_token"] = csrf_token


def csrf_ok():
    return request.form.get("csrf_token") == session.get("_csrf")


def destination_allowed(url):
    text = url.strip().lower()
    if not (text.startswith("http://") or text.startswith("https://")):
        return False
    for term in BLOCKED_TERMS:
        if term in text:
            return False
    host = (urlparse(text).hostname or "").rstrip(".")
    if not host:
        return False
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        return False
    return True


def approved_endpoint(db):
    row = db.execute("SELECT value FROM settings WHERE key = 'approved_endpoint'").fetchone()
    return row["value"] if row else DEFAULT_ENDPOINT


@app.route("/health")
def health():
    return {"status": "ok", "author": AUTHOR, "service": "meridian-diagnostics-portal"}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not csrf_ok():
            abort(400)
        username = request.form.get("username", "").strip()
        passphrase = request.form.get("passphrase", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user is not None and check_password_hash(user["passphrase_hash"], passphrase):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("home"))
        return render_template("login.html", error="Check your username and passphrase.")
    return render_template("login.html", error=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    role = session.get("role")
    if role == "patient":
        return redirect(url_for("patient_home"))
    if role == "admin":
        return redirect(url_for("admin_settings"))
    return redirect(url_for("staff_reports"))


@app.route("/patient")
def patient_home():
    if session.get("role") != "patient":
        abort(403)
    db = get_db()
    rows = db.execute(
        "SELECT id, test_name, result, reported_on FROM reports "
        "WHERE patient_username = ? ORDER BY reported_on DESC",
        (session["username"],),
    ).fetchall()
    return render_template("patient.html", reports=rows)


@app.route("/staff/reports")
def staff_reports():
    if session.get("role") not in ("staff", "admin"):
        abort(403)
    db = get_db()
    rows = db.execute(
        "SELECT id, patient_name, test_name, result, reported_on FROM reports "
        "WHERE kind = 'patient' ORDER BY id"
    ).fetchall()
    return render_template("staff_reports.html", reports=rows)


@app.route("/staff/deliveries")
def staff_deliveries():
    if session.get("role") not in ("staff", "admin"):
        abort(403)
    db = get_db()
    rows = db.execute(
        "SELECT report_id, destination, status, created_at FROM deliveries ORDER BY id DESC"
    ).fetchall()
    return render_template("deliveries.html", deliveries=rows)


@app.route("/staff/deliver", methods=["GET", "POST"])
def deliver():
    if session.get("role") not in ("staff", "admin"):
        abort(403)
    db = get_db()
    if request.method == "POST":
        if not csrf_ok():
            abort(400)
        report_id = request.form.get("report_id", "").strip()
        destination = request.form.get("destination", "").strip()
        report = db.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
        if report is None:
            return render_template("deliver.html", error="Unknown report id.", sent=None)
        if not destination:
            destination = approved_endpoint(db)
        if not destination_allowed(destination):
            return render_template(
                "deliver.html",
                error="Destination is not allowed. Use an http:// or https:// address that is not a local one.",
                sent=None,
            )
        body = {
            "report_id": report["id"],
            "patient_name": report["patient_name"],
            "test": report["test_name"],
            "result": report["result"],
            "reported_on": report["reported_on"],
            "accession_code": report["accession_code"],
        }
        try:
            requests.post(destination, json=body, timeout=5)
        except requests.RequestException as exc:
            db.execute(
                "INSERT INTO deliveries (report_id, destination, status, created_at) VALUES (?, ?, 'failed', ?)",
                (report["id"], destination, datetime.now(timezone.utc).isoformat()),
            )
            db.commit()
            return render_template(
                "deliver.html",
                error="The portal could not reach that address (" + exc.__class__.__name__ + ").",
                sent=None,
            )
        db.execute(
            "INSERT INTO deliveries (report_id, destination, status, created_at) VALUES (?, ?, 'delivered', ?)",
            (report["id"], destination, datetime.now(timezone.utc).isoformat()),
        )
        db.commit()
        return render_template("deliver.html", error=None, sent=destination)
    return render_template("deliver.html", error=None, sent=None)


@app.route("/admin/settings", methods=["GET", "POST"])
def admin_settings():
    if session.get("role") != "admin":
        abort(403)
    db = get_db()
    if request.method == "POST":
        if not csrf_ok():
            abort(400)
        endpoint = request.form.get("endpoint", "").strip()
        if not destination_allowed(endpoint):
            return render_template(
                "admin_settings.html",
                error="Destination is not allowed. Use an http:// or https:// address that is not a local one.",
                endpoint=approved_endpoint(db),
            )
        db.execute(
            "INSERT INTO settings (key, value) VALUES ('approved_endpoint', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (endpoint,),
        )
        db.commit()
        return render_template("admin_settings.html", error=None, endpoint=endpoint)
    return render_template("admin_settings.html", error=None, endpoint=approved_endpoint(db))
