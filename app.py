from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for

import db
from patterns.config import AppConfig
from patterns.facade import CheckoutFacade
from patterns.observers import EmailNotifier, StockUpdater
from patterns.order import Order
from patterns.payment import CHECKOUT
from patterns.shipping import SHIPPING

app = Flask(__name__)
app.secret_key = "tokoku-dev"  # cukup untuk flash
DB_PATH = Path(app.instance_path) / "tokoku.db"


def get_db():
    if "db" not in g:
        DB_PATH.parent.mkdir(exist_ok=True)
        g.db = db.connect(DB_PATH)
    return g.db


@app.teardown_appcontext
def close_db(_):
    if "db" in g:
        g.pop("db").close()


@app.template_filter("rupiah")
def rupiah(amount):
    return f"Rp{amount:,}".replace(",", ".")


def build_order(conn, form):
    """Validasi stok lalu rakit Order dengan Builder."""
    count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    builder = (
        Order.Builder().id(f"ORD-{count + 1:03d}").customer(form.get("customer", ""))
    )
    for p in conn.execute("SELECT * FROM products"):
        qty = int(form.get(f"qty_{p['id']}") or 0)
        if qty > p["stock"]:
            raise ValueError(f"Stok {p['name']} tidak cukup (tersisa {p['stock']})")
        if qty:
            builder.add_item(p["id"], p["name"], p["price"], qty)
    return builder.build()


def save_order(conn, order, shipping):
    cur = conn.execute(
        "INSERT INTO orders (code, customer, payment_method, shipping_method, subtotal,"
        " shipping_fee, total, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            order.code,
            order.customer,
            order.payment_method,
            shipping,
            order.subtotal,
            order.shipping_fee,
            order.total,
            order.status,
        ),
    )
    conn.executemany(
        "INSERT INTO order_items (order_id, product_id, name, price, qty) VALUES (?, ?, ?, ?, ?)",
        [(cur.lastrowid, i.product_id, i.name, i.price, i.qty) for i in order.items],
    )


@app.get("/")
def index():
    products = get_db().execute("SELECT * FROM products").fetchall()
    return render_template("index.html", products=products, config=AppConfig())


@app.post("/checkout")
def checkout():
    conn, form = get_db(), request.form
    try:
        order = build_order(conn, form)
        order.payment_method = form["payment"]
        order.add_observer(EmailNotifier(conn))
        order.add_observer(StockUpdater(conn))
        CheckoutFacade(
            CHECKOUT[form["payment"]](), SHIPPING[form["shipping"]]()
        ).place_order(order)
        save_order(conn, order, form["shipping"])
    except ValueError as e:
        conn.rollback()
        flash(str(e))
        return redirect(url_for("index"))
    conn.commit()
    return redirect(url_for("order_detail", code=order.code))


@app.get("/orders")
def orders():
    rows = get_db().execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    return render_template("orders.html", orders=rows)


@app.get("/orders/<code>")
def order_detail(code):
    conn = get_db()  # satu koneksi per request (flask.g)
    order = conn.execute("SELECT * FROM orders WHERE code = ?", (code,)).fetchone()
    if order is None:
        return "Pesanan tidak ditemukan", 404
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order["id"],))
    logs = conn.execute(
        "SELECT * FROM notification_logs WHERE order_code = ? ORDER BY id", (code,)
    )
    return render_template("order_detail.html", order=order, items=items, logs=logs)


if __name__ == "__main__":
    app.run(debug=True)
