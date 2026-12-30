import os
import secrets
import sqlite3

import requests
from flask import (Flask, abort, g, redirect, render_template, request, session,
                   url_for)
from werkzeug.security import check_password_hash

DB_PATH = os.environ.get("DB_PATH", "/data/portal.db")
RUNTIME_DIR = os.environ.get("LAB_RUNTIME_DIR", "/run/lab")
AUTHOR = "zayn-910"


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


@app.route("/health")
def health():
    return {"status": "ok", "author": AUTHOR, "service": "sunrise-family-clinic"}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not csrf_ok():
            abort(400)
        code = request.form.get("patient_code", "").strip().upper()
        passphrase = request.form.get("passphrase", "")
        db = get_db()
        patient = db.execute("SELECT * FROM patients WHERE code = ?", (code,)).fetchone()
        if patient is not None and check_password_hash(patient["passphrase_hash"], passphrase):
            session.clear()
            session["patient_id"] = patient["id"]
            session["patient_code"] = patient["code"]
            return redirect(url_for("dashboard"))
        return render_template("login.html", error="Check your patient code and passphrase.")
    return render_template("login.html", error=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def dashboard():
    if "patient_id" not in session:
        return redirect(url_for("login"))
    db = get_db()
    patient = db.execute("SELECT * FROM patients WHERE id = ?", (session["patient_id"],)).fetchone()
    records = db.execute(
        "SELECT id, test_name, result, collected_on FROM records "
        "WHERE patient_id = ? ORDER BY collected_on DESC",
        (session["patient_id"],),
    ).fetchall()
    return render_template("dashboard.html", patient=patient, records=records)


@app.route("/forward", methods=["GET", "POST"])
def forward():
    if "patient_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        if not csrf_ok():
            abort(400)
        destination = request.form.get("destination", "").strip()
        if not destination:
            return render_template("forward.html", error="Enter a destination address.", sent=None)
        db = get_db()
        record = db.execute(
            """
            SELECT r.id, r.test_name, r.result, r.collected_on, r.internal_reference,
                   p.code AS patient_code, p.name AS patient_name
            FROM records r JOIN patients p ON p.id = r.patient_id
            WHERE r.patient_id = ?
            ORDER BY r.collected_on DESC, r.id DESC
            LIMIT 1
            """,
            (session["patient_id"],),
        ).fetchone()
        body = {
            "patient_code": record["patient_code"],
            "patient_name": record["patient_name"],
            "test": record["test_name"],
            "result": record["result"],
            "collected_on": record["collected_on"],
            "internal_reference": record["internal_reference"],
        }
        try:
            requests.post(destination, json=body, timeout=5)
        except requests.RequestException as exc:
            return render_template(
                "forward.html",
                error="The portal could not reach that address (" + exc.__class__.__name__ + ").",
                sent=None,
            )
        return render_template("forward.html", error=None, sent=destination)
    return render_template("forward.html", error=None, sent=None)
