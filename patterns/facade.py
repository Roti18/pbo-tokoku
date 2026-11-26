"""Pola: Facade
Peran di TokoKu: CheckoutFacade menyatukan ongkir, pembayaran, dan transisi status jadi satu pemanggilan.
Alasan: pemanggil cukup place_order(); urutan langkah yang rumit tersembunyi di sini.
"""


class CheckoutFacade:
    def __init__(self, checkout_process, shipping_strategy):
        self.checkout = checkout_process
        self.shipping = shipping_strategy

    def place_order(self, order):
        order.shipping_fee = self.shipping.cost(order)          # Strategy
        print(f"Total pesanan {order.code}: Rp{order.total} (ongkir Rp{order.shipping_fee})")
        self.checkout.pay(order)                                # Factory Method + Adapter
        order.state.pay(order)                                  # State -> DIBAYAR, Observer
        order.state.ship(order)                                 # State -> DIKIRIM, Observer
