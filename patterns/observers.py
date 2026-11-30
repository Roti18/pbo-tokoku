"""Pola: Observer
Peran di TokoKu: EmailNotifier dan StockUpdater bereaksi tiap status pesanan berubah.
Alasan: Order tidak perlu tahu siapa saja yang peduli pada perubahan statusnya.
"""

from db import log_notification


class EmailNotifier:
    def __init__(self, db):
        self.db = db

    def update(self, order):
        message = (
            f"[Email] Kepada {order.customer}: pesanan {order.code} kini {order.status}"
        )
        print(message)
        log_notification(self.db, order.code, "email", message)


class StockUpdater:
    def __init__(self, db):
        self.db = db

    def update(self, order):
        if order.status == "DIBAYAR":  # stok dikurangi hanya saat dibayar
            for item in order.items:
                self.db.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (item.qty, item.product_id),
                )
        message = f"[Stok] Sinkronisasi stok untuk {order.code} ({order.status})"
        print(message)
        log_notification(self.db, order.code, "stok", message)
