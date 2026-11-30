"""Pola: Strategy
Peran di TokoKu: RegularShipping dan ExpressShipping menghitung ongkir dengan aturan berbeda.
Alasan: algoritma ongkir bisa ditukar tanpa mengubah Facade atau Order.
"""

from abc import ABC, abstractmethod

from patterns.config import AppConfig


class ShippingStrategy(ABC):
    @abstractmethod
    def cost(self, order): ...


class RegularShipping(ShippingStrategy):
    def cost(self, order):
        config = AppConfig()
        if order.subtotal >= config.free_shipping_threshold:
            return 0
        return config.regular_fee


class ExpressShipping(ShippingStrategy):
    def cost(self, order):
        return AppConfig().express_fee


SHIPPING = {"regular": RegularShipping, "express": ExpressShipping}
