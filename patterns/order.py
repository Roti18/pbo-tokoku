"""Pola: Builder (+ Subject dari Observer)
Peran di TokoKu: Order.Builder merakit pesanan bertahap dan memvalidasinya di build().
Alasan: pesanan punya banyak bagian opsional; Builder menjaga objek selalu valid.
"""

from collections import namedtuple

from patterns.state import BaruState

Item = namedtuple("Item", "product_id name price qty")


class Order:
    def __init__(self, code, customer, items, shipping_fee=0, payment_method=None):
        self.code, self.customer, self.items = code, customer, items
        self.shipping_fee, self.payment_method = shipping_fee, payment_method
        self.state, self.observers = BaruState(), []

    @property
    def subtotal(self):
        return sum(i.price * i.qty for i in self.items)

    @property
    def total(self):
        return self.subtotal + self.shipping_fee

    @property
    def status(self):
        return self.state.name

    def add_observer(self, observer):
        self.observers.append(observer)

    def set_state(self, state):
        self.state = state
        self.notify()

    def notify(self):
        for observer in self.observers:
            observer.update(self)

    class Builder:
        def __init__(self):
            self._code, self._customer, self._items = "", "", []

        def id(self, code):
            self._code = code
            return self

        def customer(self, name):
            self._customer = name
            return self

        def add_item(self, product_id, name, price, qty=1):
            self._items.append(Item(product_id, name, price, qty))
            return self

        def build(self):
            if not self._customer.strip():
                raise ValueError("Nama pelanggan tidak boleh kosong")
            if not self._items:
                raise ValueError("Pilih minimal 1 produk")
            if any(i.qty <= 0 for i in self._items):
                raise ValueError("Jumlah produk harus lebih dari 0")
            return Order(self._code, self._customer.strip(), self._items)
