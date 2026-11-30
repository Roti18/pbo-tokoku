"""Pola: Adapter
Peran di TokoKu: GatewayAdapter membuat ExternalGateway (kode vendor) tampil sebagai PaymentMethod.
Alasan: antarmuka vendor (sen) berbeda dari milik kita (rupiah) dan tidak boleh diubah.
"""

from patterns.payment import PaymentMethod


class ExternalGateway:  # kode vendor, jangan diubah
    def charge(self, amount_cents, currency):
        print(f"ExternalGateway: charge {currency} {amount_cents}")


class GatewayAdapter(PaymentMethod):
    def __init__(self, gateway):
        self.gateway = gateway

    def pay(self, amount_rupiah):
        self.gateway.charge(amount_rupiah * 100, "IDR")
