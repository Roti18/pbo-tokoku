"""Pola: Factory Method
Peran di TokoKu: CheckoutProcess.create_payment_method() diimplementasi CardCheckout/TransferCheckout.
Alasan: alur bayar tetap sama; subclass yang memutuskan objek pembayaran yang dipakai.
"""

from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount): ...


class TransferPayment(PaymentMethod):
    def pay(self, amount):
        print(f"Transfer bank: Rp{amount}")


class CheckoutProcess(ABC):
    @abstractmethod
    def create_payment_method(self):  # factory method
        ...

    def pay(self, order):
        self.create_payment_method().pay(order.total)


class CardCheckout(CheckoutProcess):
    def create_payment_method(self):
        from patterns.gateway import (  # impor lokal: hindari impor melingkar
            ExternalGateway,
            GatewayAdapter,
        )

        return GatewayAdapter(ExternalGateway())


class TransferCheckout(CheckoutProcess):
    def create_payment_method(self):
        return TransferPayment()


CHECKOUT = {"card": CardCheckout, "transfer": TransferCheckout}
