# TokoKu

Web toko sederhana (Flask + SQLite) untuk mendemonstrasikan 8 design pattern.

## Setup

Windows:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py        # buka http://127.0.0.1:5000
python skenario.py   # demo konsol
```

Linux/Mac:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
python skenario.py
```

Alur: Builder -> Facade -> Strategy (ongkir) -> Factory Method + Adapter (bayar) -> State -> Observer.

## Peta Pola

| Pola | Kategori | File | Kelas | Peran di TokoKu |
|---|---|---|---|---|
| Singleton | Creational | `patterns/config.py` | `AppConfig` | Satu sumber tarif & ambang gratis ongkir |
| Builder | Creational | `patterns/order.py` | `Order.Builder` | Merakit & memvalidasi pesanan |
| Factory Method | Creational | `patterns/payment.py` | `CheckoutProcess`, `CardCheckout`, `TransferCheckout` | Subclass memilih metode bayar |
| Adapter | Structural | `patterns/gateway.py` | `GatewayAdapter` | Menyesuaikan `ExternalGateway` (sen) ke `PaymentMethod` (rupiah) |
| Facade | Structural | `patterns/facade.py` | `CheckoutFacade` | Satu pintu `place_order()` |
| Strategy | Behavioral | `patterns/shipping.py` | `RegularShipping`, `ExpressShipping` | Hitung ongkir |
| State | Behavioral | `patterns/state.py` | `BaruState`, `DibayarState`, `DikirimState` | Siklus status pesanan |
| Observer | Behavioral | `patterns/observers.py` | `EmailNotifier`, `StockUpdater` | Notifikasi & stok saat status berubah |

## Penjelasan Kode

### Alur keseluruhan

```
Builder -> Facade -> Strategy (ongkir) -> Factory Method + Adapter (bayar) -> State -> Observer
```

Semuanya bisa dilihat di satu tempat, `CheckoutFacade.place_order()`:

```python
def place_order(self, order):
    order.shipping_fee = self.shipping.cost(order)          # Strategy
    print(f"Total pesanan {order.code}: Rp{order.total} (ongkir Rp{order.shipping_fee})")
    self.checkout.pay(order)                                # Factory Method + Adapter
    order.state.pay(order)                                  # State -> DIBAYAR, Observer
    order.state.ship(order)                                 # State -> DIKIRIM, Observer
```

Contoh pemakaian lengkap (isi `skenario.py`):

```python
order = (Order.Builder().id("ORD-001").customer("Budi")
         .add_item(1, "Keyboard", 350000).add_item(2, "Mouse", 200000).build())
order.add_observer(EmailNotifier(conn))
order.add_observer(StockUpdater(conn))
CheckoutFacade(CardCheckout(), RegularShipping()).place_order(order)
```

Output:

```
Total pesanan ORD-001: Rp550000 (ongkir Rp0)
ExternalGateway: charge IDR 55000000
[Email] Kepada Budi: pesanan ORD-001 kini DIBAYAR
[Stok] Sinkronisasi stok untuk ORD-001 (DIBAYAR)
[Email] Kepada Budi: pesanan ORD-001 kini DIKIRIM
[Stok] Sinkronisasi stok untuk ORD-001 (DIKIRIM)
```

### 1. Singleton: `patterns/config.py`

`AppConfig()` selalu mengembalikan objek yang sama, karena `__new__` hanya membuat instance sekali.
Isinya `free_shipping_threshold=500_000`, `regular_fee=15_000`, `express_fee=30_000`.

```python
AppConfig() is AppConfig()          # True
AppConfig().regular_fee             # 15000
```

Dipakai oleh `RegularShipping` (aturan ongkir) dan halaman katalog (catatan gratis ongkir).
Risikonya: dependensi tersembunyi (kelas mana pun bisa memanggilnya tanpa terlihat di parameter) dan sulit diuji.

### 2. Builder: `patterns/order.py`

`Order` punya banyak bagian (kode, pelanggan, item, ongkir, status, observer). `Order.Builder`
merakitnya lewat method berantai, lalu `build()` memvalidasi sebelum objek jadi.

```python
order = Order.Builder().id("ORD-009").customer("Ani").add_item(4, "Flashdisk", 80000, qty=2).build()
order.subtotal   # 160000
order.status     # "BARU"
```

`build()` melempar `ValueError` jika nama kosong, tidak ada item, atau qty <= 0:

```python
Order.Builder().id("X").customer("").build()     # ValueError: Nama pelanggan tidak boleh kosong
Order.Builder().id("X").customer("Ani").build()  # ValueError: Pilih minimal 1 produk
```

`Order` juga berperan sebagai subject Observer: `add_observer()`, `notify()`, dan `set_state()`
(mengganti state lalu memanggil `notify()`).

### 3. Strategy: `patterns/shipping.py`

Setiap strategi punya method `cost(order)` yang sama, hanya aturannya berbeda.
`SHIPPING` memetakan nilai form ke kelas strategi.

```python
RegularShipping().cost(order)   # 0 jika subtotal >= 500000, selain itu 15000
ExpressShipping().cost(order)   # selalu 30000
```

| Subtotal | Reguler | Ekspres |
|---|---|---|
| Rp550.000 | Rp0 | Rp30.000 |
| Rp95.000 | Rp15.000 | Rp30.000 |

Menambah jenis pengiriman baru cukup membuat kelas baru dan menambahnya ke `SHIPPING`.

### 4. Factory Method: `patterns/payment.py`

`CheckoutProcess.pay()` menjalankan langkah yang sama untuk semua pembayaran. Yang berbeda hanya
objek pembayaran yang dibuat oleh `create_payment_method()` (factory method), dan itu diputuskan subclass.

```python
CardCheckout().pay(order)       # membuat GatewayAdapter -> memanggil ExternalGateway
TransferCheckout().pay(order)   # membuat TransferPayment -> "Transfer bank: Rp95000"
CHECKOUT["card"]()              # dipilih dari form web
```

### 5. Adapter: `patterns/gateway.py`

`ExternalGateway.charge(amount_cents, currency)` adalah kode vendor yang tidak boleh diubah, dan
antarmukanya (sen) tidak cocok dengan `PaymentMethod.pay(amount_rupiah)`. `GatewayAdapter`
menjembataninya:

```python
GatewayAdapter(ExternalGateway()).pay(550000)
# ExternalGateway: charge IDR 55000000
```

### 6. State: `patterns/state.py`

Perilaku pesanan bergantung pada state saat ini, jadi tidak ada `if status == ...` di `Order`.
Siklusnya `BARU -> DIBAYAR -> DIKIRIM`. `DikirimState` adalah state akhir.

```python
order.state.pay(order)    # BARU -> DIBAYAR
order.state.ship(order)   # DIBAYAR -> DIKIRIM
order.state.pay(order)    # ValueError: Pesanan berstatus DIKIRIM, tidak bisa dibayar
```

Operasi yang tidak diizinkan pada suatu state otomatis ditolak oleh kelas dasar `OrderState`.

### 7. Observer: `patterns/observers.py`

Setiap kali `set_state()` dipanggil, `Order.notify()` memanggil `update(order)` pada semua observer.
Keduanya mencetak ke konsol dan menulis ke tabel `notification_logs`.

| Observer | Saat DIBAYAR | Saat DIKIRIM |
|---|---|---|
| `EmailNotifier` | cetak + log email | cetak + log email |
| `StockUpdater` | kurangi stok produk + log | hanya log |

Setelah checkout Budi di web, stok Keyboard turun dari 20 ke 19 dan Mouse dari 30 ke 29.
Log tampil di halaman detail pesanan sebagai "Jejak Observer".

### 8. Facade: `patterns/facade.py`

Pemanggil (route Flask maupun `skenario.py`) cukup membuat `CheckoutFacade(checkout, shipping)` dan
memanggil `place_order(order)`. Urutan ongkir, bayar, dan perubahan status tersembunyi di dalamnya.

```python
CheckoutFacade(CHECKOUT["transfer"](), SHIPPING["express"]()).place_order(order)
```

### Aplikasi web: `app.py`

| Route | Fungsi |
|---|---|
| `GET /` | Katalog produk dan form pesan |
| `POST /checkout` | Validasi stok, rakit order (Builder), jalankan Facade, simpan ke DB, redirect ke detail |
| `GET /orders` | Daftar semua pesanan |
| `GET /orders/<code>` | Detail pesanan dan jejak Observer |

Alur `POST /checkout`:

1. `build_order()` membuat kode `ORD-001`, `ORD-002`, ... dari jumlah baris `orders`, mengecek stok, lalu memanggil Builder.
2. Dua observer dipasang, lalu `CheckoutFacade(...).place_order(order)` dijalankan.
3. `save_order()` menyimpan order dan item, lalu `commit()`.
4. Jika ada `ValueError` (stok kurang, nama kosong, dll.), `rollback()` membatalkan semuanya, pesan ditampilkan lewat `flash`, dan pengguna kembali ke `/`.

Satu koneksi database dipakai per request lewat `flask.g` dan ditutup di `teardown_appcontext`.
Filter Jinja `rupiah` mengubah `550000` menjadi `Rp550.000`.

### Database: `schema.sql` dan `db.py`

Empat tabel: `products`, `orders`, `order_items`, `notification_logs` (uang disimpan sebagai integer rupiah).
`db.connect(path)` membuka koneksi dengan `row_factory=sqlite3.Row` dan menjalankan `schema.sql`
(termasuk 5 produk awal) jika tabel belum ada. Flask memakai `instance/tokoku.db`, sedangkan
`skenario.py` memakai `":memory:"` sehingga tidak meninggalkan file.
