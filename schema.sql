CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER, stock INTEGER);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY, code TEXT UNIQUE, customer TEXT, payment_method TEXT,
    shipping_method TEXT, subtotal INTEGER, shipping_fee INTEGER, total INTEGER,
    status TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id), name TEXT, price INTEGER, qty INTEGER);
CREATE TABLE notification_logs (
    id INTEGER PRIMARY KEY, order_code TEXT, channel TEXT, message TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);

INSERT INTO products (name, price, stock) VALUES
    ('Keyboard', 350000, 20), ('Mouse', 200000, 30), ('Headset', 450000, 15),
    ('Flashdisk', 80000, 50), ('Webcam', 300000, 10);
