from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(_name_)
DB_NAME = "inventory.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS Product(
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS Location(
        location_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS ProductMovement(
        movement_id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        from_location INTEGER,
        to_location INTEGER,
        product_id INTEGER,
        qty INTEGER,
        FOREIGN KEY (from_location) REFERENCES Location(location_id),
        FOREIGN KEY (to_location) REFERENCES Location(location_id),
        FOREIGN KEY (product_id) REFERENCES Product(product_id)
    )''')
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return render_template("base.html")

@app.route('/products')
def products():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM Product")
    products = cur.fetchall()
    conn.close()
    return render_template("products.html", products=products)

@app.route('/add_product', methods=['POST'])
def add_product():
    name = request.form['name']
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO Product (name) VALUES (?)", (name,))
    conn.commit()
    conn.close()
    return redirect(url_for('products'))

@app.route('/locations')
def locations():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM Location")
    locations = cur.fetchall()
    conn.close()
    return render_template("locations.html", locations=locations)

@app.route('/add_location', methods=['POST'])
def add_location():
    name = request.form['name']
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO Location (name) VALUES (?)", (name,))
    conn.commit()
    conn.close()
    return redirect(url_for('locations'))

@app.route('/movements')
def movements():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM ProductMovement")
    movements = cur.fetchall()
    cur.execute("SELECT * FROM Product")
    products = cur.fetchall()
    cur.execute("SELECT * FROM Location")
    locations = cur.fetchall()
    conn.close()
    return render_template("movements.html", movements=movements, products=products, locations=locations)

@app.route('/add_movement', methods=['POST'])
def add_movement():
    product_id = request.form['product_id']
    from_location = request.form.get('from_location') or None
    to_location = request.form.get('to_location') or None
    qty = int(request.form['qty'])
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute('''INSERT INTO ProductMovement (timestamp, from_location, to_location, product_id, qty)
                   VALUES (?, ?, ?, ?, ?)''',
                (timestamp, from_location, to_location, product_id, qty))
    conn.commit()
    conn.close()
    return redirect(url_for('movements'))

@app.route('/report')
def report():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    query = '''
        SELECT p.name, l.name, 
        COALESCE(SUM(CASE WHEN pm.to_location = l.location_id THEN pm.qty ELSE 0 END),0) -
        COALESCE(SUM(CASE WHEN pm.from_location = l.location_id THEN pm.qty ELSE 0 END),0) AS qty
        FROM Product p, Location l
        LEFT JOIN ProductMovement pm ON p.product_id = pm.product_id
        GROUP BY p.name, l.name
        HAVING qty <> 0
    '''
    cur.execute(query)
    report_data = cur.fetchall()
    conn.close()
    return render_template("report.html", report=report_data)

if _name_ == "_main_":
    init_db()
    app.run(debug=True)