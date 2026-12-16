
from app.database import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT * FROM orders")
orders = cursor.fetchall()

print("DANH SACH DON HANG:")
print("-" * 60)

for order in orders:
    print(
        f"Ma don: {order['order_id']} | "
        f"Khach hang: {order['customer_name']} | "
        f"Trang thai: {order['status']} | "
        f"Thanh toan: {order['payment_status']} | "
        f"Giao hang: {order['shipping_status']} | "
        f"Dia chi: {order['shipping_address']} | "
        f"So tien: {order['total_amount']:,} VND"
    )

conn.close()
