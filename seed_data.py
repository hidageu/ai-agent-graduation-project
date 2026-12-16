
from app.database import get_connection

def seed_data():
    conn = get_connection()

    orders = [
        (
            "DH001",
            "Nguyen Van An",
            "completed",
            "paid",
            "delivered",
            "Ha Noi",
            1500000
        ),
        (
            "DH002",
            "Tran Thi Binh",
            "pending",
            "paid",
            "not_shipped",
            "Hai Phong",
            2500000
        ),
        (
            "DH003",
            "Le Van Cuong",
            "processing",
            "paid",
            "not_shipped",
            "Da Nang",
            3200000
        ),
        (
            "DH004",
            "Pham Thi Dung",
            "shipping",
            "paid",
            "shipped",
            "Ho Chi Minh",
            1800000
        ),
        (
            "DH005",
            "Hoang Van Em",
            "pending",
            "unpaid",
            "not_shipped",
            "Ha Noi",
            900000
        )
    ]

    try:
        conn.executemany("""
            INSERT OR IGNORE INTO orders (
                order_id,
                customer_name,
                status,
                payment_status,
                shipping_status,
                shipping_address,
                total_amount
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, orders)

        conn.commit()
        print("Da them du lieu don hang mau thanh cong!")

    except Exception as e:
        conn.rollback()
        print("Loi:", e)

    finally:
        conn.close()


if __name__ == "__main__":
    seed_data()
