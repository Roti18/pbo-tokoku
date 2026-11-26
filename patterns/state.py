"""Pola: State
Peran di TokoKu: BaruState -> DibayarState -> DikirimState mengatur siklus pesanan.
Alasan: transisi ilegal ditolak oleh objek state, tanpa if-else status di Order.
"""


class OrderState:
    name = ""

    def pay(self, order):
        raise ValueError(f"Pesanan berstatus {self.name}, tidak bisa dibayar")

    def ship(self, order):
        raise ValueError(f"Pesanan berstatus {self.name}, tidak bisa dikirim")


class BaruState(OrderState):
    name = "BARU"

    def pay(self, order):
        order.set_state(DibayarState())


class DibayarState(OrderState):
    name = "DIBAYAR"

    def ship(self, order):
        order.set_state(DikirimState())


class DikirimState(OrderState):  # final: tidak ada transisi lagi
    name = "DIKIRIM"
