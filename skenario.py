"""Demo konsol: skenario slide 10 (DB in-memory)."""
import db
from patterns.facade import CheckoutFacade
from patterns.observers import EmailNotifier, StockUpdater
from patterns.order import Order
from patterns.payment import CardCheckout
from patterns.shipping import ExpressShipping, RegularShipping

conn = db.connect(":memory:")
order = (Order.Builder().id("ORD-001").customer("Budi")
         .add_item(1, "Keyboard", 350000).add_item(2, "Mouse", 200000).build())
order.add_observer(EmailNotifier(conn))
order.add_observer(StockUpdater(conn))
CheckoutFacade(CardCheckout(), RegularShipping()).place_order(order)

print("\n--- Demo State ilegal ---")
try:
    order.state.pay(order)
except ValueError as e:
    print(e)

print("\n--- Demo Strategy ---")
small = Order.Builder().id("ORD-002").customer("Ani").add_item(4, "Flashdisk", 80000).build()
print("Reguler, subtotal < 500000:", RegularShipping().cost(small))
print("Ekspres:", ExpressShipping().cost(small))
