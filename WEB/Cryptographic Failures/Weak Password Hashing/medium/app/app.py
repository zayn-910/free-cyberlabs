import hashlib
import os
import sqlite3

from flask import Flask, g, jsonify, redirect, request, session, url_for

app = Flask(__name__)
app.secret_key = "carepoint-dev-secret"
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
        """CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            doctor TEXT NOT NULL,
            date TEXT NOT NULL,
            notes TEXT NOT NULL
        )"""
    )
    db.commit()
    db.close()


BASE_CSS = """
:root{--blue:#2563eb;--blue-dark:#1e3a8a;--blue-light:#dbeafe;--bg:#f1f5f9;--card:#fff;--text:#0f172a;--muted:#64748b;--border:#e2e8f0;--danger:#dc2626;--green:#16a34a}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',system-ui,-apple-system,sans-serif;background:var(--bg);color:var(--text);line-height:1.6}
.topbar{background:linear-gradient(135deg,var(--blue-dark),var(--blue));color:#fff;padding:0 2rem;height:64px;display:flex;align-items:center;justify-content:space-between;box-shadow:0 2px 8px rgba(0,0,0,.12)}
.topbar .brand{display:flex;align-items:center;gap:.6rem;font-size:1.25rem;font-weight:700;letter-spacing:.3px}
.topbar .brand .icon{font-size:1.5rem}
.topbar nav a{color:rgba(255,255,255,.85);text-decoration:none;margin-left:1.5rem;font-size:.92rem;font-weight:500;transition:color .2s}
.topbar nav a:hover{color:#fff}
.container{max-width:920px;margin:2.5rem auto;padding:0 1.5rem}
.hero{background:linear-gradient(135deg,var(--blue-light),#eff6ff);border-radius:16px;padding:2.5rem;margin-bottom:1.5rem;border:1px solid var(--blue-light)}
.hero h1{color:var(--blue-dark);font-size:1.8rem;margin-bottom:.6rem}
.hero p{color:var(--text);max-width:620px}
.card{background:var(--card);border-radius:12px;padding:1.5rem;margin-bottom:1rem;border:1px solid var(--border);box-shadow:0 1px 3px rgba(0,0,0,.04)}
.card h2{font-size:1.1rem;color:var(--blue-dark);margin-bottom:.6rem;display:flex;align-items:center;gap:.4rem}
.card p{color:var(--muted)}
.btn{display:inline-block;background:var(--blue);color:#fff;padding:.6rem 1.4rem;border-radius:8px;text-decoration:none;border:none;font-size:.9rem;font-weight:600;cursor:pointer;transition:background .2s}
.btn:hover{background:var(--blue-dark)}
.btn-outline{background:transparent;color:var(--blue);border:2px solid var(--blue)}
.btn-outline:hover{background:var(--blue-light)}
input[type=text],input[type=password],input[type=email]{width:100%;padding:.6rem .8rem;border:1.5px solid var(--border);border-radius:8px;font-size:.92rem;margin:.3rem 0 .8rem;transition:border .2s}
input:focus{outline:none;border-color:var(--blue)}
.form-wrap{max-width:420px;margin:0 auto}
.form-wrap label{font-size:.85rem;font-weight:600;color:var(--muted);display:block;margin-top:.5rem}
.badge{display:inline-block;padding:.2rem .6rem;border-radius:20px;font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.5px}
.badge-admin{background:var(--blue-light);color:var(--blue-dark)}
.badge-doctor{background:#f3e8ff;color:#6b21a8}
.badge-nurse{background:#dcfce7;color:#166534}
.badge-patient{background:#fef3c7;color:#92400e}
.list-row{display:flex;justify-content:space-between;align-items:center;padding:.8rem 0;border-bottom:1px solid var(--border)}
.list-row:last-child{border-bottom:none}
.alert{padding:.8rem 1rem;border-radius:8px;margin-bottom:1rem}
.alert-error{background:#fef2f2;color:var(--danger);border:1px solid #fecaca}
.alert-info{background:var(--blue-light);color:var(--blue-dark);border:1px solid #bfdbfe}
.table{width:100%;border-collapse:collapse}
.table th{text-align:left;font-size:.78rem;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);padding:.6rem;border-bottom:2px solid var(--border)}
.table td{padding:.7rem .6rem;border-bottom:1px solid var(--border);font-size:.9rem}
.table tr:hover td{background:#f8fafc}
.mono{font-family:'Courier New',monospace;font-size:.82rem;color:var(--muted)}
footer{margin-top:3rem;padding:1.5rem;text-align:center;color:var(--muted);font-size:.85rem;border-top:1px solid var(--border)}
footer a{color:var(--blue)}
.flag-box{background:#f0fdf4;border:2px solid #86efac;border-radius:10px;padding:1.2rem;text-align:center}
.flag-box code{font-size:1.1rem;color:#166534;font-family:'Courier New',monospace;font-weight:600}
.code-block{background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:.8rem;font-family:'Courier New',monospace;font-size:.85rem;overflow-x:auto}
"""


def page(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — CarePoint Clinic</title>
<style>{BASE_CSS}</style></head><body>
<div class="topbar">
  <div class="brand"><span class="icon">🏥</span> CarePoint Clinic</div>
  <nav>
    <a href="/">Home</a>
    <a href="/login">Sign in</a>
    <a href="/register">Register</a>
    <a href="/dashboard">Dashboard</a>
    <a href="/api/docs">API docs</a>
  </nav>
</div>
<div class="container">
{body}
</div>
<footer>Lab by zayn-910 · CarePoint Clinic &middot; Patient care and records management demo</footer>
</body></html>"""


@app.after_request
def add_author_header(resp):
    resp.headers["X-Lab-Author"] = "zayn-910"
    return resp


@app.route("/")
def home():
    body = """
<div class="hero">
  <h1>Care that keeps you connected</h1>
  <p>Book visits, download your medical records and stay in touch with your care team — all through one secure portal.</p>
  <p style="margin-top:1rem"><a class="btn" href="/login">Sign in</a> &nbsp; <a class="btn btn-outline" href="/register">Register</a></p>
</div>
<div class="card"><h2>📥 Download your records</h2><p>Signed-in patients can export their profile and visit history as JSON directly from their dashboard.</p></div>
<div class="card"><h2>👥 Care team</h2><p>Doctors, nurses and reception staff keep the diary running every day, all through this same portal.</p></div>
<div class="card"><h2>🔍 API docs</h2><p>The portal exposes a small JSON API. Visit the <a href="/api/docs">API docs</a> page to see the available endpoints.</p></div>"""
    return page("Home", body)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "CarePoint Clinic", "author": "zayn-910"})


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        digest = hashlib.sha256(password.encode()).hexdigest()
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
<h2>🔑 Sign in to CarePoint</h2>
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
        digest = hashlib.sha256(password.encode()).hexdigest()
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
        "SELECT * FROM visits WHERE user_id = ? ORDER BY date", (user["id"],)
    ).fetchall()
    if rows:
        rows_html = "".join(
            f"<tr><td>{r['date']}</td><td>{r['doctor']}</td><td>{r['notes']}</td></tr>"
            for r in rows
        )
        table = f"""<table class="table"><thead><tr><th>Date</th><th>Doctor</th><th>Notes</th></tr></thead><tbody>{rows_html}</tbody></table>"""
    else:
        table = "<p style='color:var(--muted)'>You have no visits yet.</p>"
    body = f"""
<div class="hero" style="padding:1.5rem">
  <h1>Welcome back, {user['full_name']}</h1>
  <p>Role: {role_badge(user['role'])}</p>
</div>
<div class="card"><h2>📅 Your visits</h2>{table}</div>
<div class="card"><h2>📄 Your records</h2>
<p>Download your full profile and visit history as JSON.</p>
<p style="margin-top:.8rem"><a class="btn" href="/api/export/{user['id']}">Download my records</a></p>
</div>"""
    return page("Dashboard", body)


@app.route("/api/docs")
def api_docs():
    body = """
<div class="hero" style="padding:1.5rem">
  <h1>📡 API documentation</h1>
  <p>The CarePoint portal exposes a small JSON API for client applications.</p>
</div>
<div class="card">
<h2>Endpoints</h2>
<table class="table">
<thead><tr><th>Method</th><th>Path</th><th>Description</th></tr></thead>
<tbody>
<tr><td><span class="badge badge-admin">GET</span></td><td><span class="mono">/health</span></td><td>Service status check</td></tr>
<tr><td><span class="badge badge-admin">GET</span></td><td><span class="mono">/api/export/&lt;id&gt;</span></td><td>Download a user's records as JSON (signed-in users)</td></tr>
<tr><td><span class="badge badge-admin">GET</span></td><td><span class="mono">/api/users/&lt;id&gt;</span></td><td>Public profile lookup</td></tr>
</tbody>
</table>
</div>
<div class="card">
<h2>Notes</h2>
<p>The records export endpoint accepts a user identifier in the path. Signed-in users can access it. Administrator exports are restricted.</p>
</div>"""
    return page("API docs", body)


@app.route("/api/users/<user_id>")
def user_profile(user_id):
    try:
        uid = int(user_id)
    except ValueError:
        return jsonify({"error": "invalid id"}), 400
    row = get_db().execute(
        "SELECT id, username, full_name, role FROM users WHERE id = ?", (uid,)
    ).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))


@app.route("/api/export/<user_id>")
def export_records(user_id):
    if not current_user():
        return jsonify({"error": "sign in required"}), 401
    if user_id == "1":
        return jsonify({"error": "administrator exports are restricted"}), 403
    try:
        uid = int(user_id)
    except ValueError:
        return jsonify({"error": "invalid id"}), 400
    row = get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    visits = get_db().execute(
        "SELECT date, doctor, notes FROM visits WHERE user_id = ? ORDER BY date", (uid,)
    ).fetchall()
    return jsonify(
        {
            "id": row["id"],
            "username": row["username"],
            "email": row["email"],
            "full_name": row["full_name"],
            "role": row["role"],
            "password_hash": row["password_hash"],
            "visits": [dict(v) for v in visits],
        }
    )


@app.route("/admin")
def admin():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    if user["role"] != "admin":
        return page("Admin", """<div class="alert alert-error">🔒 Administrators only. This page is restricted to staff administrators.</div>"""), 403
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
