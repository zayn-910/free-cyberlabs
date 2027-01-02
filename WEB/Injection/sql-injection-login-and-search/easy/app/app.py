import os
import sqlite3

from flask import (
    Flask,
    request,
    redirect,
    url_for,
    session,
    render_template_string,
    jsonify,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_KEY", "pageturn-local-dev-key")

DB_PATH = os.environ.get("DB_PATH", "/app/data/app.db")

FOOTER = '<footer class="foot">Lab by zayn-910</footer>'

STYLE = """
:root{--ink:#1f2933;--muted:#6b7280;--brand:#7c3aed;--bg:#f7f7fb;}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--ink);}
.wrap{max-width:760px;margin:40px auto;padding:0 20px;}
.card{background:#fff;border:1px solid #ececf3;border-radius:14px;padding:28px;box-shadow:0 6px 24px rgba(20,20,40,.04);}
h1{margin:0 0 6px;font-size:24px;}
.sub{color:var(--muted);margin:0 0 20px;}
label{display:block;font-size:13px;font-weight:600;margin:14px 0 6px;}
input{width:100%;padding:11px 12px;border:1px solid #d7d7e0;border-radius:9px;font-size:15px;}
button{margin-top:18px;background:var(--brand);color:#fff;border:0;border-radius:9px;padding:12px 18px;font-size:15px;font-weight:600;cursor:pointer;}
.err{background:#fdecea;color:#b71c1c;border:1px solid #f5c6c2;padding:10px 12px;border-radius:9px;margin-bottom:14px;}
.note{background:#fff7e6;border:1px solid #ffe2a8;border-radius:10px;padding:14px;margin-top:18px;}
.pill{display:inline-block;background:#efe7ff;color:#5b21b6;font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px;}
.foot{margin-top:26px;padding-top:14px;border-top:1px solid #ececf3;color:#9aa0aa;font-size:13px;}
"""

LOGIN_HTML = """
<!doctype html><html><head><meta charset="utf-8"><title>PageTurn — Member sign-in</title>
<style>""" + STYLE + """</style></head><body><div class="wrap"><div class="card">
<h1>PageTurn Books</h1>
<p class="sub">Member sign-in for the Riverside branch lending library.</p>
{% if error %}<div class="err">{{ error }}</div>{% endif %}
<form method="post" action="/login">
  <label for="member_id">Member ID</label>
  <input id="member_id" name="member_id" type="text" autocomplete="off" placeholder="e.g. m1001" required>
  <label for="pin">PIN</label>
  <input id="pin" name="pin" type="password" autocomplete="off" placeholder="4-digit PIN" required>
  <button type="submit">Sign in</button>
</form>
</div>""" + FOOTER + """</div></body></html>
"""

DASHBOARD_HTML = """
<!doctype html><html><head><meta charset="utf-8"><title>PageTurn — Account</title>
<style>""" + STYLE + """</style></head><body><div class="wrap"><div class="card">
<h1>Welcome, {{ name }}</h1>
<p class="sub">Your library account.</p>
<p>Membership tier: <span class="pill">{{ tier }}</span></p>
{% if memo %}<div class="note"><strong>Internal staff memo</strong><br>{{ memo }}</div>{% endif %}
<p style="margin-top:18px"><a href="/logout">Sign out</a></p>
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


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "author": "zayn-910",
        "service": "PageTurn member portal",
    })


@app.route("/")
def index():
    if "member" in session:
        return redirect(url_for("dashboard"))
    return render_template_string(LOGIN_HTML)


@app.route("/login", methods=["GET"])
def login_page():
    return render_template_string(LOGIN_HTML)


@app.route("/login", methods=["POST"])
def do_login():
    member_id = request.form.get("member_id", "")
    pin = request.form.get("pin", "")

    query = (
        "SELECT id, name, tier FROM members WHERE member_id = '"
        + member_id
        + "' AND pin = '"
        + pin
        + "'"
    )
    conn = get_db()
    try:
        row = conn.execute(query).fetchone()
    finally:
        conn.close()

    if row:
        session["member"] = row["name"]
        session["tier"] = row["tier"]
        return redirect(url_for("dashboard"))

    return render_template_string(LOGIN_HTML, error="Member ID or PIN not recognized.")


@app.route("/dashboard")
def dashboard():
    if "member" not in session:
        return redirect(url_for("login_page"))
    name = session.get("member")
    tier = session.get("tier")
    memo = ""
    if tier == "admin":
        conn = get_db()
        try:
            r = conn.execute(
                "SELECT memo FROM members WHERE name = ?", (name,)
            ).fetchone()
            memo = r["memo"] if r else ""
        finally:
            conn.close()
    return render_template_string(DASHBOARD_HTML, name=name, tier=tier, memo=memo)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081)
