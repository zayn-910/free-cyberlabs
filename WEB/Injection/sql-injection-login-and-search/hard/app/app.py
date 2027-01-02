import os
import re
import hashlib
import sqlite3

from flask import (
    Flask,
    request,
    redirect,
    session,
    render_template_string,
    jsonify,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_KEY", "nimbus-console-dev-key")

DB_PATH = os.environ.get("DB_PATH", "/app/data/app.db")
FLAG_PATH = "/run/lab/flag"

FOOTER = '<footer class="foot">Lab by zayn-910</footer>'

STYLE = """
:root{--ink:#1f2933;--muted:#6b7280;--brand:#0e7490;--bg:#f7f7fb;}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--ink);}
.wrap{max-width:840px;margin:40px auto;padding:0 20px;}
.card{background:#fff;border:1px solid #ececf3;border-radius:14px;padding:28px;box-shadow:0 6px 24px rgba(20,20,40,.04);}
h1{margin:0 0 6px;font-size:24px;}
.sub{color:var(--muted);margin:0 0 20px;}
label{display:block;font-size:13px;font-weight:600;margin:12px 0 6px;}
input{width:100%;padding:11px 12px;border:1px solid #d7d7e0;border-radius:9px;font-size:15px;}
button{margin-top:16px;background:var(--brand);color:#fff;border:0;border-radius:9px;padding:12px 18px;font-size:15px;font-weight:600;cursor:pointer;}
.err{background:#fdecea;color:#b71c1c;border:1px solid #f5c6c2;padding:10px 12px;border-radius:9px;margin-bottom:14px;}
.note{background:#ecfeff;border:1px solid #a5f3fc;border-radius:10px;padding:14px;margin-top:18px;word-break:break-all;}
.pill{display:inline-block;background:#e0f2fe;color:#075985;font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px;}
.foot{margin-top:26px;padding-top:14px;border-top:1px solid #ececf3;color:#9aa0aa;font-size:13px;}
table{width:100%;border-collapse:collapse;margin-top:16px;}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #eee;font-size:14px;}
th{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em;}
.empty{color:var(--muted);margin-top:14px;}
a{color:var(--brand);}
"""

LOGIN_HTML = """
<!doctype html><html><head><meta charset="utf-8"><title>Nimbus Health — Clinician sign-in</title>
<style>""" + STYLE + """</style></head><body><div class="wrap"><div class="card">
<h1>Nimbus Health</h1>
<p class="sub">Clinician console. Sign in with your practice email and access code.</p>
{% if error %}<div class="err">{{ error }}</div>{% endif %}
<form method="post" action="/login">
  <label for="email">Practice email</label>
  <input id="email" name="email" type="text" autocomplete="off" placeholder="you@nimbus.health" required>
  <label for="code">Access code</label>
  <input id="code" name="code" type="password" autocomplete="off" placeholder="access code" required>
  <button type="submit">Sign in</button>
</form>
<p style="margin-top:18px"><a href="/lookup">Public record lookup &rarr;</a></p>
</div>""" + FOOTER + """</div></body></html>
"""

WELCOME_HTML = """
<!doctype html><html><head><meta charset="utf-8"><title>Nimbus Health — Console</title>
<style>""" + STYLE + """</style></head><body><div class="wrap"><div class="card">
<h1>Welcome, {{ name }}</h1>
<p class="sub">Signed in as <span class="pill">{{ role }}</span></p>
<p>Your console shows your own schedule only. The admin console is a separate, token-gated page.</p>
<p style="margin-top:18px"><a href="/lookup">Public record lookup &rarr;</a> &nbsp; <a href="/logout">Sign out</a></p>
</div>""" + FOOTER + """</div></body></html>
"""

LOOKUP_HTML = """
<!doctype html><html><head><meta charset="utf-8"><title>Nimbus Health — Record lookup</title>
<style>""" + STYLE + """</style></head><body><div class="wrap"><div class="card">
<h1>Public record lookup</h1>
<p class="sub">Patients can check their record by reference number.</p>
<form method="get" action="/lookup">
  <div>
    <label for="ref">Reference number</label>
    <input id="ref" name="ref" type="text" autocomplete="off" placeholder="e.g. 1001" value="{{ q }}">
  </div>
  <button type="submit">Look up</button>
</form>
{% if msg %}<p class="empty">{{ msg }}</p>{% endif %}
{% if rows %}
<table>
  <thead><tr><th>#</th><th>Patient</th><th>Date of birth</th></tr></thead>
  <tbody>
  {% for r in rows %}
    <tr><td>{{ r.id }}</td><td>{{ r.patient }}</td><td>{{ r.dob }}</td></tr>
  {% endfor %}
  </tbody>
</table>
{% endif %}
<p style="margin-top:18px"><a href="/">Back to sign-in</a></p>
</div>""" + FOOTER + """</div></body></html>
"""

CONSOLE_HTML = """
<!doctype html><html><head><meta charset="utf-8"><title>Nimbus Health — Admin console</title>
<style>""" + STYLE + """</style></head><body><div class="wrap"><div class="card">
<h1>Admin console</h1>
{% if ok %}
<p class="sub">Token accepted.</p>
<div class="note"><strong>Protected practice note</strong><br>{{ note }}</div>
{% else %}
<p class="sub">Console locked. Supply a valid console token with <code>?token=</code>.</p>
{% endif %}
<p style="margin-top:18px"><a href="/">Back to sign-in</a></p>
</div>""" + FOOTER + """</div></body></html>
"""


@app.after_request
def _headers(resp):
    resp.headers["X-Lab-Author"] = "zayn-910"
    return resp


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def tidy(ref):
    # Recurring input tidy for the lookup: strips a set of SQL keywords and markers.
    prev = None
    cur = str(ref)
    while cur != prev:
        prev = cur
        cur = re.sub(r"(?i)union|or|sleep|benchmark|/\*|\*/|--|#", "", cur)
    return cur


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "author": "zayn-910",
        "service": "Nimbus Health clinician console",
    })


@app.route("/")
def index():
    if "name" in session:
        return render_template_string(WELCOME_HTML, name=session["name"], role=session["role"])
    return render_template_string(LOGIN_HTML)


@app.route("/login", methods=["GET"])
def login_page():
    return render_template_string(LOGIN_HTML)


@app.route("/login", methods=["POST"])
def do_login():
    email = request.form.get("email", "")
    code = request.form.get("code", "")
    digest = hashlib.sha256(code.encode()).hexdigest()

    conn = get_db()
    try:
        row = conn.execute(
            "SELECT name, role FROM clinicians WHERE email = ? AND code_hash = ?",
            (email, digest),
        ).fetchone()
    finally:
        conn.close()

    if row:
        session["name"] = row["name"]
        session["role"] = row["role"]
        return render_template_string(WELCOME_HTML, name=row["name"], role=row["role"])

    return render_template_string(LOGIN_HTML, error="Email or access code not recognized.")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/lookup")
def lookup():
    ref = request.args.get("ref", "")
    if ref.strip() == "":
        return render_template_string(LOOKUP_HTML, q="", rows=[], msg="")
    cleaned = tidy(ref)
    query = "SELECT id, patient, dob FROM records WHERE ref = " + cleaned
    conn = get_db()
    try:
        rows = conn.execute(query).fetchall()
        msg = "" if rows else "No record matches that reference number."
    except sqlite3.Error:
        rows = []
        msg = "We couldn't process that reference number."
    finally:
        conn.close()
    return render_template_string(LOOKUP_HTML, q=ref, rows=rows, msg=msg)


@app.route("/console")
def console():
    token = request.args.get("token", "")
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT value FROM secrets WHERE label = ?", ("console_token",)
        ).fetchone()
    finally:
        conn.close()
    stored = row["value"] if row else ""

    if token and token == stored:
        try:
            with open(FLAG_PATH, "r") as fh:
                note = fh.read().strip()
        except OSError:
            note = ""
        return render_template_string(CONSOLE_HTML, note=note, ok=True)

    return render_template_string(CONSOLE_HTML, note="", ok=False)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8083)
