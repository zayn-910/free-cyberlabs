import os
import re
import sqlite3

from flask import (
    Flask,
    request,
    render_template_string,
    jsonify,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_KEY", "pageturn-catalog-dev-key")

DB_PATH = os.environ.get("DB_PATH", "/app/data/app.db")

FOOTER = '<footer class="foot">Lab by zayn-910</footer>'

STYLE = """
:root{--ink:#1f2933;--muted:#6b7280;--brand:#0f766e;--bg:#f7f7fb;}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--bg);color:var(--ink);}
.wrap{max-width:820px;margin:40px auto;padding:0 20px;}
.card{background:#fff;border:1px solid #ececf3;border-radius:14px;padding:28px;box-shadow:0 6px 24px rgba(20,20,40,.04);}
h1{margin:0 0 6px;font-size:24px;}
.sub{color:var(--muted);margin:0 0 20px;}
form{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end;}
label{display:block;font-size:13px;font-weight:600;margin-bottom:6px;}
input[type=text]{flex:1;min-width:240px;padding:11px 12px;border:1px solid #d7d7e0;border-radius:9px;font-size:15px;}
button{background:var(--brand);color:#fff;border:0;border-radius:9px;padding:12px 18px;font-size:15px;font-weight:600;cursor:pointer;}
table{width:100%;border-collapse:collapse;margin-top:18px;}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #eee;font-size:14px;}
th{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em;}
.empty{color:var(--muted);margin-top:16px;}
.foot{margin-top:26px;padding-top:14px;border-top:1px solid #ececf3;color:#9aa0aa;font-size:13px;}
"""

SEARCH_HTML = """
<!doctype html><html><head><meta charset="utf-8"><title>PageTurn — Catalog search</title>
<style>""" + STYLE + """</style></head><body><div class="wrap"><div class="card">
<h1>PageTurn Books — Catalog</h1>
<p class="sub">Staff catalog search. Find titles by keyword.</p>
<form method="get" action="/search">
  <div style="flex:1;min-width:240px">
    <label for="q">Search titles</label>
    <input id="q" name="q" type="text" autocomplete="off" placeholder="e.g. library" value="{{ q }}">
  </div>
  <button type="submit">Search</button>
</form>
{% if msg %}<p class="empty">{{ msg }}</p>{% endif %}
{% if rows %}
<table>
  <thead><tr><th>#</th><th>Title</th><th>Author</th><th>Year</th></tr></thead>
  <tbody>
  {% for r in rows %}
    <tr><td>{{ r.id }}</td><td>{{ r.title }}</td><td>{{ r.author }}</td><td>{{ r.year }}</td></tr>
  {% endfor %}
  </tbody>
</table>
{% endif %}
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


def tidy(text):
    # Catalog input tidy: strips comment markers and the word OR before the query runs.
    return re.sub(r"(?i)or|/\*|\*/|--|#", "", text)


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "author": "zayn-910",
        "service": "PageTurn catalog search",
    })


@app.route("/")
def home():
    return render_template_string(SEARCH_HTML, q="", rows=[], msg="")


@app.route("/search")
def search():
    q = request.args.get("q", "")
    cleaned = tidy(q)
    query = (
        "SELECT id, title, author, year FROM books WHERE title LIKE '%"
        + cleaned
        + "%'"
    )
    conn = get_db()
    try:
        rows = conn.execute(query).fetchall()
        msg = "" if rows else "No titles matched \"%s\"." % q
    except sqlite3.Error:
        rows = []
        msg = "The catalog could not process that search."
    finally:
        conn.close()
    return render_template_string(SEARCH_HTML, q=q, rows=rows, msg=msg)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8082)
