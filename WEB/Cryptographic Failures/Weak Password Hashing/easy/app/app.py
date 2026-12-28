import hashlib
import os
import sqlite3

from flask import Flask, g, jsonify, redirect, request, session, url_for

app = Flask(__name__)
app.secret_key = "citycare-dev-secret"
app.config["SESSION_COOKIE_HTTPONLY"] = True

DB_PATH = os.environ.get("DB_PATH", "/data/clinic.db")
FLAG_PATH = "/run/lab/flag"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.execute(
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )"""
    )
    db.execute(
        """CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            doctor TEXT NOT NULL,
            date TEXT NOT NULL,
            reason TEXT NOT NULL
        )"""
    )
    db.commit()
    db.close()


BASE_CSS = """
:root{--teal:#0d9488;--teal-dark:#115e59;--teal-light:#ccfbf1;--bg:#f8fafc;--card:#fff;--text:#0f172a;--muted:#64748b;--border:#e2e8f0;--danger:#dc2626;--amber:#f59e0b}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',system-ui,-apple-system,sans-serif;background:var(--bg);color:var(--text);line-height:1.6}
.topbar{background:linear-gradient(135deg,var(--teal-dark),var(--teal));color:#fff;padding:0 2rem;height:64px;display:flex;align-items:center;justify-content:space-between;box-shadow:0 2px 8px rgba(0,0,0,.12)}
.topbar .brand{display:flex;align-items:center;gap:.6rem;font-size:1.25rem;font-weight:700;letter-spacing:.3px}
.topbar .brand .icon{font-size:1.5rem}
.topbar nav a{color:rgba(255,255,255,.85);text-decoration:none;margin-left:1.5rem;font-size:.92rem;font-weight:500;transition:color .2s}
.topbar nav a:hover{color:#fff}
.container{max-width:920px;margin:2.5rem auto;padding:0 1.5rem}
.hero{background:linear-gradient(135deg,var(--teal-light),#f0fdfa);border-radius:16px;padding:2.5rem;margin-bottom:1.5rem;border:1px solid var(--teal-light)}
.hero h1{color:var(--teal-dark);font-size:1.8rem;margin-bottom:.6rem}
.hero p{color:var(--text);max-width:620px}
.card{background:var(--card);border-radius:12px;padding:1.5rem;margin-bottom:1rem;border:1px solid var(--border);box-shadow:0 1px 3px rgba(0,0,0,.04)}
.card h2{font-size:1.1rem;color:var(--teal-dark);margin-bottom:.6rem;display:flex;align-items:center;gap:.4rem}
.card p{color:var(--muted)}
.btn{display:inline-block;background:var(--teal);color:#fff;padding:.6rem 1.4rem;border-radius:8px;text-decoration:none;border:none;font-size:.9rem;font-weight:600;cursor:pointer;transition:background .2s}
.btn:hover{background:var(--teal-dark)}
.btn-outline{background:transparent;color:var(--teal);border:2px solid var(--teal)}
.btn-outline:hover{background:var(--teal-light)}
input[type=text],input[type=password],input[type=email]{width:100%;padding:.6rem .8rem;border:1.5px solid var(--border);border-radius:8px;font-size:.92rem;margin:.3rem 0 .8rem;transition:border .2s}
input:focus{outline:none;border-color:var(--teal)}
.form-wrap{max-width:420px;margin:0 auto}
.form-wrap label{font-size:.85rem;font-weight:600;color:var(--muted);display:block;margin-top:.5rem}
.badge{display:inline-block;padding:.2rem .6rem;border-radius:20px;font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.5px}
.badge-admin{background:var(--teal-light);color:var(--teal-dark)}
.badge-nurse{background:#dbeafe;color:#1e40af}
.badge-patient{background:#fef3c7;color:#92400e}
.badge-staff{background:#f3e8ff;color:#6b21a8}
.list-row{display:flex;justify-content:space-between;align-items:center;padding:.8rem 0;border-bottom:1px solid var(--border)}
.list-row:last-child{border-bottom:none}
.alert{padding:.8rem 1rem;border-radius:8px;margin-bottom:1rem}
.alert-error{background:#fef2f2;color:var(--danger);border:1px solid #fecaca}
.alert-info{background:var(--teal-light);color:var(--teal-dark);border:1px solid #99f6e4}
.table{width:100%;border-collapse:collapse}
.table th{text-align:left;font-size:.78rem;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);padding:.6rem;border-bottom:2px solid var(--border)}
.table td{padding:.7rem .6rem;border-bottom:1px solid var(--border);font-size:.9rem}
.table tr:hover td{background:#f8fafc}
.mono{font-family:'Courier New',monospace;font-size:.82rem;color:var(--muted)}
footer{margin-top:3rem;padding:1.5rem;text-align:center;color:var(--muted);font-size:.85rem;border-top:1px solid var(--border)}
footer a{color:var(--teal)}
.flag-box{background:#f0fdf4;border:2px solid #86efac;border-radius:10px;padding:1.2rem;text-align:center}
.flag-box code{font-size:1.1rem;color:#166534;font-family:'Courier New',monospace;font-weight:600}
"""


def page(title, body, nav=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — CityCare Clinic Portal</title>
<style>{BASE_CSS}</style></head><body>
<div class="topbar">
  <div class="brand"><span class="icon">🏥</span> CityCare Clinic Portal</div>
  <nav>
    <a href="/">Home</a>
    <a href="/login">Sign in</a>
    <a href="/register">Register</a>
    <a href="/dashboard">Dashboard</a>
    <a href="/api/staff">Staff directory</a>
  </nav>
</div>
<div class="container">
{body}
</div>
<footer>Lab by zayn-910 · CityCare Clinic Portal &middot; Patient care management demo</footer>
</body></html>"""


@app.after_request
def add_author_header(resp):
    resp.headers["X-Lab-Author"] = "zayn-910"
    return resp


@app.route("/")
def home():
    body = """
<div class="hero">
  <h1>Your neighbourhood clinic, online</h1>
  <p>Book appointments, review your visit history and stay on top of your health — all in one place. Sign in to manage your care.</p>
  <p style="margin-top:1rem"><a class="btn" href="/login">Sign in</a> &nbsp; <a class="btn btn-outline" href="/register">Create an account</a></p>
</div>
<div class="card"><h2>🕐 Opening hours</h2><p>Monday to Saturday, 9:00–18:00. Walk-ins welcome for general consultations.</p></div>
<div class="card"><h2>🩺 Services</h2><p>General check-ups, vaccinations, dental care, physiotherapy and follow-up consultations.</p></div>
<div class="card"><h2>📋 How it works</h2>
<p>Register an account → book an appointment → view your visit history in the dashboard. Staff use the same portal to keep the appointment diary running.</p>
</div>"""
    return page("Home", body)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "CityCare Clinic Portal", "author": "zayn-910"})


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        digest = hashlib.md5(password.encode()).hexdigest()
        row = get_db().execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ?",
            (username, digest),
        ).fetchone()
        if row:
            session["user_id"] = row["id"]
            return redirect(url_for("dashboard"))
        return page("Sign in", f"""<div class="alert alert-error">Invalid username or password.</div>{login_form()}""")
    return page("Sign in", login_form())


def login_form():
    return """<div class="form-wrap">
<div class="card">
<h2>🔑 Sign in to CityCare</h2>
<form method="post">
<label>Username</label>
<input type="text" name="username" required autofocus>
<label>Password</label>
<input type="password" name="password" required>
<button class="btn" type="submit" style="width:100%">Sign in</button>
</form>
<p style="text-align:center;margin-top:1rem;font-size:.88rem">No account? <a href="/register">Register here</a></p>
</div></div>"""


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        full_name = request.form.get("full_name", "").strip()
        password = request.form.get("password", "")
        digest = hashlib.md5(password.encode()).hexdigest()
        try:
            get_db().execute(
                "INSERT INTO users (username, email, full_name, role, password_hash) VALUES (?, ?, ?, 'patient', ?)",
                (username, email, full_name, digest),
            )
            get_db().commit()
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            return page("Register", f"""<div class="alert alert-error">That username is already taken.</div>{register_form()}""")
    return page("Register", register_form())


def register_form():
    return """<div class="form-wrap">
<div class="card">
<h2>📝 Create your account</h2>
<form method="post">
<label>Username</label>
<input type="text" name="username" required>
<label>Email</label>
<input type="email" name="email" required>
<label>Full name</label>
<input type="text" name="full_name" required>
<label>Password</label>
<input type="password" name="password" required>
<button class="btn" type="submit" style="width:100%">Create account</button>
</form>
<p style="text-align:center;margin-top:1rem;font-size:.88rem">Already have an account? <a href="/login">Sign in</a></p>
</div></div>"""


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def role_badge(role):
    cls = {"admin": "badge-admin", "nurse": "badge-nurse", "patient": "badge-patient"}.get(role, "badge-staff")
    return f'<span class="badge {cls}">{role}</span>'


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    rows = get_db().execute(
        "SELECT * FROM appointments WHERE user_id = ? ORDER BY date", (user["id"],)
    ).fetchall()
    if rows:
        rows_html = "".join(
            f"<tr><td>{r['date']}</td><td>{r['doctor']}</td><td>{r['reason']}</td></tr>"
            for r in rows
        )
        table = f"""<table class="table"><thead><tr><th>Date</th><th>Doctor</th><th>Reason</th></tr></thead><tbody>{rows_html}</tbody></table>"""
    else:
        table = "<p style='color:var(--muted)'>You have no appointments yet.</p>"
    body = f"""
<div class="hero" style="padding:1.5rem">
  <h1>Welcome back, {user['full_name']}</h1>
  <p>Role: {role_badge(user['role'])}</p>
</div>
<div class="card"><h2>📅 Your appointments</h2>{table}</div>"""
    return page("Dashboard", body)


@app.route("/api/staff")
def staff():
    rows = get_db().execute(
        "SELECT id, username, email, full_name, role, password_hash FROM users ORDER BY id"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/admin")
def admin():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    if user["role"] != "admin":
        return page("Admin", """<div class="alert alert-error">🔒 Administrators only. This page is restricted to staff administrators.</div>""", ), 403
    try:
        with open(FLAG_PATH) as f:
            flag = f.read().strip()
    except OSError:
        flag = "flag not available"
    body = f"""
<div class="card">
<h2>✅ Administrator area</h2>
<p>Welcome, {user['full_name']}. You have administrator access to this portal.</p>
<div class="flag-box" style="margin-top:1rem"><code>{flag}</code></div>
</div>"""
    return page("Admin", body)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
