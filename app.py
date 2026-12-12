import os
import json
import sqlite3
import hashlib
from datetime import datetime, timezone
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort
from blockchain import Blockchain
from io import BytesIO
import qrcode

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "traceability.db")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-development-secret")
chain = Blockchain()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                variety TEXT,
                farmer TEXT NOT NULL,
                farm_location TEXT,
                harvest_date TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_code TEXT NOT NULL,
                stage TEXT NOT NULL,
                description TEXT NOT NULL,
                actor TEXT NOT NULL,
                location TEXT,
                event_time TEXT NOT NULL,
                block_index INTEGER NOT NULL,
                FOREIGN KEY(product_code) REFERENCES products(product_code)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS blocks (
                block_index INTEGER PRIMARY KEY,
                timestamp TEXT NOT NULL,
                data TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                block_hash TEXT NOT NULL
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
        if count == 0:
            chain.create_genesis_block()
            save_block(chain.chain[0], conn)

def save_block(block, conn=None):
    own_conn = conn is None
    conn = conn or get_db()
    conn.execute(
        "INSERT OR IGNORE INTO blocks(block_index,timestamp,data,previous_hash,block_hash) VALUES(?,?,?,?,?)",
        (block["index"], block["timestamp"], json.dumps(block["data"], sort_keys=True),
         block["previous_hash"], block["hash"])
    )
    if own_conn:
        conn.commit()
        conn.close()

def load_chain():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM blocks ORDER BY block_index").fetchall()
    chain.chain = []
    for row in rows:
        chain.chain.append({
            "index": row["block_index"],
            "timestamp": row["timestamp"],
            "data": json.loads(row["data"]),
            "previous_hash": row["previous_hash"],
            "hash": row["block_hash"]
        })
    if not chain.chain:
        chain.create_genesis_block()

def add_event(product_code, stage, description, actor, location):
    event_time = datetime.now(timezone.utc).isoformat(timespec="seconds")
    event = {
        "type": "traceability_event",
        "product_code": product_code,
        "stage": stage,
        "description": description,
        "actor": actor,
        "location": location or "",
        "event_time": event_time
    }
    load_chain()
    block = chain.add_block(event)
    with get_db() as conn:
        conn.execute("""
            INSERT INTO events(product_code,stage,description,actor,location,event_time,block_index)
            VALUES(?,?,?,?,?,?,?)
        """, (product_code, stage, description, actor, location or "", event_time, block["index"]))
        save_block(block, conn)
    return block

@app.route("/")
def index():
    with get_db() as conn:
        products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
        event_count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        block_count = conn.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
    return render_template("index.html", products=products, event_count=event_count, block_count=block_count)

@app.route("/products/new", methods=["GET", "POST"])
def new_product():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        farmer = request.form.get("farmer", "").strip()
        if not name or not farmer:
            flash("Product name and farmer name are required.", "error")
            return redirect(url_for("new_product"))
        code = "AGRI-" + datetime.now().strftime("%y%m%d%H%M%S%f")[-12:]
        product = {
            "type": "product_registered",
            "product_code": code,
            "name": name,
            "variety": request.form.get("variety", "").strip(),
            "farmer": farmer,
            "farm_location": request.form.get("farm_location", "").strip(),
            "harvest_date": request.form.get("harvest_date", "").strip()
        }
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        load_chain()
        block = chain.add_block(product)
        with get_db() as conn:
            conn.execute("""
                INSERT INTO products(product_code,name,variety,farmer,farm_location,harvest_date,created_at)
                VALUES(?,?,?,?,?,?,?)
            """, (code, name, product["variety"], farmer, product["farm_location"],
                  product["harvest_date"], created_at))
            save_block(block, conn)
        flash(f"Product registered successfully. Product code: {code}", "success")
        return redirect(url_for("product_detail", code=code))
    return render_template("new_product.html")

@app.route("/products/<code>")
def product_detail(code):
    with get_db() as conn:
        product = conn.execute("SELECT * FROM products WHERE product_code=?", (code,)).fetchone()
        events = conn.execute("SELECT * FROM events WHERE product_code=? ORDER BY id", (code,)).fetchall()
    if not product:
        abort(404)
    return render_template("product.html", product=product, events=events)

@app.route("/products/<code>/event", methods=["POST"])
def add_product_event(code):
    with get_db() as conn:
        product = conn.execute("SELECT product_code FROM products WHERE product_code=?", (code,)).fetchone()
    if not product:
        abort(404)
    stage = request.form.get("stage", "").strip()
    description = request.form.get("description", "").strip()
    actor = request.form.get("actor", "").strip()
    if not all([stage, description, actor]):
        flash("Stage, description and responsible person are required.", "error")
        return redirect(url_for("product_detail", code=code))
    block = add_event(code, stage, description, actor, request.form.get("location", "").strip())
    flash(f"Traceability event added in blockchain block #{block['index']}.", "success")
    return redirect(url_for("product_detail", code=code))

@app.route("/verify")
def verify():
    load_chain()
    valid, message = chain.is_valid()
    return render_template("verify.html", valid=valid, message=message, blocks=chain.chain)

@app.route("/products/<code>/qr")
def product_qr(code):
    with get_db() as conn:
        product = conn.execute("SELECT product_code FROM products WHERE product_code=?", (code,)).fetchone()
    if not product:
        abort(404)
    public_url = request.url_root.rstrip("/") + url_for("product_detail", code=code)
    img = qrcode.make(public_url)
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png", download_name=f"{code}_qr.png")

@app.route("/demo/tamper")
def tamper_demo():
    # Demonstration only: changes a stored block payload without recalculating its hash.
    with get_db() as conn:
        row = conn.execute("SELECT block_index, data FROM blocks WHERE block_index > 0 ORDER BY block_index LIMIT 1").fetchone()
        if not row:
            flash("Register a product first to run the tampering demonstration.", "error")
            return redirect(url_for("index"))
        changed = json.loads(row["data"])
        changed["tampered_demo"] = True
        conn.execute("UPDATE blocks SET data=? WHERE block_index=?",
                     (json.dumps(changed, sort_keys=True), row["block_index"]))
    flash("Demo tampering applied to a stored block. Open Verify Blockchain to see the integrity check fail.", "success")
    return redirect(url_for("verify"))

@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
