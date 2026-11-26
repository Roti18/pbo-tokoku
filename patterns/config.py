"""Pola: Singleton
Peran di TokoKu: AppConfig menyimpan ambang gratis ongkir dan tarif ongkir.
Alasan: aturan bisnis harus satu sumber; semua kelas membaca nilai yang sama.
"""


class AppConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.free_shipping_threshold = 500_000
            cls._instance.regular_fee = 15_000
            cls._instance.express_fee = 30_000
        return cls._instance

    # Risiko Singleton: dependensi tersembunyi (dipanggil dari mana saja) dan sulit diuji.
