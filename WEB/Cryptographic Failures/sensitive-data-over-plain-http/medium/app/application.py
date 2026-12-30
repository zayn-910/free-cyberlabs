import os
import secrets
import sqlite3
from datetime import datetime, timezone

import requests
from flask import (Flask, abort, g, redirect, render_template, request, session,
                   url_for)
from werkzeug.security import check_password_hash

DB_PATH = os.environ.get("DB_PATH", "/data/claims.db")
RUNTIME_DIR = os.environ.get("LAB_RUNTIME_DIR", "/run/lab")
AUTHOR = "zayn-910"
APPROVED_DOMAIN = "northstar-partners.example"
BLOCKED_TERMS = ("localhost", "127.0.0.1", "0.0.0.0")
BATCH_LABEL = "2026-12"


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
    if APPROVED_DOMAIN not in text:
        return False
    for term in BLOCKED_TERMS:
        if term in text:
            return False
    return True


@app.route("/health")
def health():
    return {"status": "ok", "author": AUTHOR, "service": "northstar-claims-console"}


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
            return redirect(url_for("claims"))
        return render_template("login.html", error="Check your username and passphrase.")
    return render_template("login.html", error=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def dashboard():
    return redirect(url_for("claims"))


@app.route("/claims")
def claims():
    if "user_id" not in session:
        return redirect(url_for("login"))
    db = get_db()
    rows = db.execute(
        "SELECT id, member_name, policy_number, status, amount_cents, submitted_on "
        "FROM claims WHERE status != 'audit' ORDER BY id"
    ).fetchall()
    return render_template("claims.html", claims=rows)


@app.route("/export", methods=["GET", "POST"])
def export():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        if not csrf_ok():
            abort(400)
        destination = request.form.get("destination", "").strip()
        if not destination_allowed(destination):
            return render_template(
                "export.html",
                error="Destination must be an approved partner address (" + APPROVED_DOMAIN + ").",
                sent=None,
            )
        db = get_db()
        rows = db.execute("SELECT * FROM claims ORDER BY id").fetchall()
        body = {
            "batch": BATCH_LABEL,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "claims": [dict(row) for row in rows],
        }
        try:
            requests.post(destination, json=body, timeout=5)
        except requests.RequestException as exc:
            return render_template(
                "export.html",
                error="The console could not reach that address (" + exc.__class__.__name__ + ").",
                sent=None,
            )
        return render_template("export.html", error=None, sent=destination)
    return render_template("export.html", error=None, sent=None)
