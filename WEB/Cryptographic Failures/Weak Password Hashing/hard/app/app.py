import hashlib
import os
import sqlite3

from flask import Flask, g, jsonify, redirect, request, session, url_for

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static"), static_url_path="/static")
app.secret_key = "medicare-dev-secret"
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
        """CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            test_name TEXT NOT NULL,
            date TEXT NOT NULL,
            result TEXT NOT NULL
        )"""
    )
    db.commit()
    db.close()


@app.before_request
def guard_migration_files():
    if "backup" in request.path:
        forwarded = request.headers.get("X-Forwarded-For", "")
        if forwarded != "127.0.0.1":
            return jsonify({"error": "migration files are for internal use only"}), 403
    return None


BASE_CSS = """
:root{--slate:#475569;--slate-dark:#1e293b;--slate-light:#f1f5f9;--teal:#0d9488;--bg:#f8fafc;--card:#fff;--text:#0f172a;--muted:#64748b;--border:#e2e8f0;--danger:#dc2626;--amber:#f59e0b}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',system-ui,-apple-system,sans-serif;background:var(--bg);color:var(--text);line-height:1.6}
.topbar{background:linear-gradient(135deg,#1e293b,#334155);color:#fff;padding:0 2rem;height:64px;display:flex;align-items:center;justify-content:space-between;box-shadow:0 2px 8px rgba(0,0,0,.15)}
.topbar .brand{display:flex;align-items:center;gap:.6rem;font-size:1.25rem;font-weight:700;letter-spacing:.3px}
.topbar .brand .icon{font-size:1.5rem}
.topbar nav a{color:rgba(255,255,255,.8);text-decoration:none;margin-left:1.5rem;font-size:.92rem;font-weight:500;transition:color .2s}
.topbar nav a:hover{color:#fff}
.container{max-width:920px;margin:2.5rem auto;padding:0 1.5rem}
.hero{background:linear-gradient(135deg,#e2e8f0,#f1f5f9);border-radius:16px;padding:2.5rem;margin-bottom:1.5rem;border:1px solid var(--border)}
.hero h1{color:var(--slate-dark);font-size:1.8rem;margin-bottom:.6rem}
.hero p{color:var(--text);max-width:620px}
.card{background:var(--card);border-radius:12px;padding:1.5rem;margin-bottom:1rem;border:1px solid var(--border);box-shadow:0 1px 3px rgba(0,0,0,.04)}
.card h2{font-size:1.1rem;color:var(--slate-dark);margin-bottom:.6rem;display:flex;align-items:center;gap:.4rem}
.card p{color:var(--muted)}
.btn{display:inline-block;background:var(--slate);color:#fff;padding:.6rem 1.4rem;border-radius:8px;text-decoration:none;border:none;font-size:.9rem;font-weight:600;cursor:pointer;transition:background .2s}
.btn:hover{background:var(--slate-dark)}
.btn-outline{background:transparent;color:var(--slate);border:2px solid var(--slate)}
.btn-outline:hover{background:var(--slate-light)}
input[type=text],input[type=password],input[type=email]{width:100%;padding:.6rem .8rem;border:1.5px solid var(--border);border-radius:8px;font-size:.92rem;margin:.3rem 0 .8rem;transition:border .2s}
input:focus{outline:none;border-color:var(--slate)}
.form-wrap{max-width:420px;margin:0 auto}
.form-wrap label{font-size:.85rem;font-weight:600;color:var(--muted);display:block;margin-top:.5rem}
.badge{display:inline-block;padding:.2rem .6rem;border-radius:20px;font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.5px}
.badge-admin{background:#d1fae5;color:#065f46}
.badge-doctor{background:#dbeafe;color:#1e40af}
.badge-nurse{background:#fce7f3;color:#9d174d}
.badge-patient{background:#fef3c7;color:#92400e}
.list-row{display:flex;justify-content:space-between;align-items:center;padding:.8rem 0;border-bottom:1px solid var(--border)}
.list-row:last-child{border-bottom:none}
.alert{padding:.8rem 1rem;border-radius:8px;margin-bottom:1rem}
.alert-error{background:#fef2f2;color:var(--danger);border:1px solid #fecaca}
.alert-info{background:#e2e8f0;color:var(--slate-dark);border:1px solid var(--border)}
.table{width:100%;border-collapse:collapse}
.table th{text-align:left;font-size:.78rem;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);padding:.6rem;border-bottom:2px solid var(--border)}
.table td{padding:.7rem .6rem;border-bottom:1px solid var(--border);font-size:.9rem}
.table tr:hover td{background:#f8fafc}
.mono{font-family:'Courier New',monospace;font-size:.82rem;color:var(--muted)}
footer{margin-top:3rem;padding:1.5rem;text-align:center;color:var(--muted);font-size:.85rem;border-top:1px solid var(--border)}
footer a{color:var(--slate)}
.flag-box{background:#f0fdf4;border:2px solid #86efac;border-radius:10px;padding:1.2rem;text-align:center}
.flag-box code{font-size:1.1rem;color:#166534;font-family:'Courier New',monospace;font-weight:600}
.code-block{background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:.8rem;font-family:'Courier New',monospace;font-size:.85rem;overflow-x:auto}
"""


def page(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — MediCare Hospital Portal</title>
<style>{BASE_CSS}</style></head><body>
<div class="topbar">
  <div class="brand"><span class="icon">🏥</span> MediCare Hospital Portal</div>
  <nav>
    <a href="/">Home</a>
    <a href="/login">Sign in</a>
    <a href="/register">Register</a>
    <a href="/dashboard">Dashboard</a>
    <a href="/api/users">Staff directory</a>
  </nav>
</div>
<div class="container">
{body}
</div>
<footer>Lab by zayn-910 · MediCare Hospital Portal &middot; Appointments, reports &amp; care management demo</footer>
</body></html>"""


@app.after_request
def add_author_header(resp):
    resp.headers["X-Lab-Author"] = "zayn-910"
    return resp


@app.route("/")
def home():
    body = """
<div class="hero">
  <h1>Hospital care, made simple</h1>
  <p>Book appointments, view test reports and access staff information — all through one portal for patients and employees alike.</p>
  <p style="margin-top:1rem"><a class="btn" href="/login">Sign in</a> &nbsp; <a class="btn btn-outline" href="/register">Register</a></p>
</div>
<div class="card"><h2>🩺 Patient services</h2><p>Book appointments and view test reports after signing in. Your dashboard keeps a record of every visit.</p></div>
<div class="card"><h2>🏥 Hospital notice</h2><p>Outpatient clinics run Monday to Saturday, 9:00–17:00. Emergency care is available around the clock, every day of the week.</p></div>
<div class="card"><h2>👥 Staff directory</h2><p>A public directory of hospital staff is available via the <a href="/api/users">staff directory API</a>.</p></div>"""
    return page("Home", body)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "MediCare Hospital Portal", "author": "zayn-910"})


@app.route("/robots.txt")
def robots():
    return """User-agent: *
Disallow: /admin/
Disallow: /static/backups/
""", 200, {"Content-Type": "text/plain"}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        digest = hashlib.sha1(password.encode()).hexdigest()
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
<h2>🔑 Sign in to MediCare</h2>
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
        digest = hashlib.sha1(password.encode()).hexdigest()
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
    cls = {"admin": "badge-admin", "doctor": "badge-doctor", "nurse": "badge-nurse", "patient": "badge-patient"}.get(role, "badge-patient")
    return f'<span class="badge {cls}">{role}</span>'


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    rows = get_db().execute(
        "SELECT * FROM reports WHERE user_id = ? ORDER BY date", (user["id"],)
    ).fetchall()
    if rows:
        rows_html = "".join(
            f"<tr><td>{r['date']}</td><td>{r['test_name']}</td><td>{r['result']}</td></tr>"
            for r in rows
        )
        table = f"""<table class="table"><thead><tr><th>Date</th><th>Test</th><th>Result</th></tr></thead><tbody>{rows_html}</tbody></table>"""
    else:
        table = "<p style='color:var(--muted)'>You have no reports yet.</p>"
    body = f"""
<div class="hero" style="padding:1.5rem">
  <h1>Welcome back, {user['full_name']}</h1>
  <p>Role: {role_badge(user['role'])}</p>
</div>
<div class="card"><h2>📋 Your test reports</h2>{table}</div>"""
    return page("Dashboard", body)


@app.route("/api/users")
def staff_directory():
    rows = get_db().execute(
        "SELECT id, username, full_name, role FROM users ORDER BY id"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/admin")
def admin():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    if user["role"] != "admin":
        return page("Admin", """<div class="alert alert-error">🔒 Administrators only. This page is restricted to hospital administrators.</div>"""), 403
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
