import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, jsonify, flash
from matcher import CITIES, CATEGORIES, find_matches

app = Flask(__name__)
app.secret_key = "wastematch-dev"
DB = "wastematch.db"

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    d = g.pop("db", None)
    if d: d.close()

SCHEMA = """CREATE TABLE IF NOT EXISTS listings(
 id INTEGER PRIMARY KEY, kind TEXT CHECK(kind IN('offer','need')), company TEXT, material TEXT,
 category TEXT, quantity REAL, quality TEXT, city TEXT, description TEXT,
 created TEXT DEFAULT CURRENT_TIMESTAMP)"""
SEED = [
 ("offer","SteelCraft Industries","Mild steel offcuts","Metal",1200,"A","Faridabad","clean mild steel sheet offcuts from press shop"),
 ("need","Rathi Foundry","Scrap steel for melting","Metal",1000,"B","Ghaziabad","steel scrap offcuts for induction furnace melting"),
 ("offer","PackWell Ltd","Corrugated cardboard","Paper & Pulp",800,"B","Noida","used corrugated cardboard boxes and sheets"),
 ("need","GreenPulp Mills","Waste paper for pulping","Paper & Pulp",1500,"C","Delhi","cardboard and waste paper for recycled pulp"),
 ("offer","PolyForm Plastics","HDPE regrind","Plastic",500,"A","Gurugram","clean HDPE plastic regrind from moulding"),
 ("need","Eco Pipes Pvt Ltd","HDPE granules","Plastic",600,"B","Greater Noida","HDPE plastic regrind for pipe manufacturing"),
 ("offer","Fabrica Textiles","Cotton fabric scraps","Textile",300,"B","Jaipur","cotton cutting waste from garment unit"),
 ("need","Reborn Fibres","Cotton waste","Textile",400,"C","Ludhiana","cotton fabric waste for recycled yarn"),
]

def init():
    with sqlite3.connect(DB) as c:
        c.execute(SCHEMA)
        if not c.execute("SELECT 1 FROM listings").fetchone():
            c.executemany("INSERT INTO listings(kind,company,material,category,quantity,quality,city,description) VALUES(?,?,?,?,?,?,?,?)", SEED)

@app.route("/")
def index():
    q, cat, kind = request.args.get("q", ""), request.args.get("category", ""), request.args.get("kind", "")
    sql, args = "SELECT * FROM listings WHERE (material LIKE ? OR company LIKE ? OR description LIKE ?)", [f"%{q}%"] * 3
    if cat: sql += " AND category=?"; args.append(cat)
    if kind: sql += " AND kind=?"; args.append(kind)
    rows = db().execute(sql + " ORDER BY id DESC", args).fetchall()
    return render_template("index.html", rows=rows, cats=CATEGORIES, q=q, cat=cat, kind=kind)

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        f = request.form
        try:
            qty = float(f["quantity"]); assert qty > 0 and f["city"] in CITIES and f["category"] in CATEGORIES
            assert f["kind"] in ("offer", "need") and f["quality"] in "ABC" and f["company"].strip() and f["material"].strip()
        except (ValueError, AssertionError, KeyError):
            flash("Check the form: every field is required and quantity must be above 0.")
            return render_template("add.html", cats=CATEGORIES, cities=CITIES, f=f), 400
        cur = db().execute("INSERT INTO listings(kind,company,material,category,quantity,quality,city,description) VALUES(?,?,?,?,?,?,?,?)",
            (f["kind"], f["company"].strip(), f["material"].strip(), f["category"], qty, f["quality"], f["city"], f["description"].strip()))
        db().commit()
        return redirect(url_for("match", id=cur.lastrowid))
    return render_template("add.html", cats=CATEGORIES, cities=CITIES, f={})

def _matches(id):
    d = db()
    me = d.execute("SELECT * FROM listings WHERE id=?", (id,)).fetchone()
    if not me: return None, []
    other = "need" if me["kind"] == "offer" else "offer"
    return me, find_matches(me, d.execute("SELECT * FROM listings WHERE kind=?", (other,)).fetchall())

@app.route("/match/<int:id>")
def match(id):
    me, ms = _matches(id)
    return render_template("match.html", me=me, ms=ms) if me else ("Listing not found", 404)

@app.route("/api/match/<int:id>")
def api_match(id):
    me, ms = _matches(id)
    if not me: return jsonify(error="not found"), 404
    return jsonify(listing=me["company"], matches=[{"company": m["listing"]["company"], "score": m["score"], **m["parts"]} for m in ms])

init()
if __name__ == "__main__":
    app.run(debug=True)
