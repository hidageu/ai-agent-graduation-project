
from app.database import get_connection


def get_order(order_id: str):
    """
    Tra cứu thông tin đơn hàng theo mã đơn.
    """

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT * FROM orders WHERE order_id = ?",
            (order_id,)
        )

        order = cursor.fetchone()

        if order is None:
            return {
                "success": False,
                "message": f"Khong tim thay don hang {order_id}"
            }

        return {
            "success": True,
            "data": dict(order)
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }

    finally:
        conn.close()

def cancel_order(
    order_id: str,
    operation_id: str,
    confirmed: bool = False
):
    """
    Huy don hang neu dap ung dieu kien nghiep vu.
    """

    if not confirmed:
        return {
            "success": False,
            "message": "Can xac nhan truoc khi huy don hang."
        }

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Kiem tra don hang
        cursor.execute(
            "SELECT * FROM orders WHERE order_id = ?",
            (order_id,)
        )
        order = cursor.fetchone()

        if order is None:
            return {
                "success": False,
                "message": "Khong tim thay don hang."
            }

        # 2. Kiem tra dieu kien nghiep vu
        if order["payment_status"] != "paid":
            return {
                "success": False,
                "message": "Don hang chua thanh toan, khong the huy."
            }

        if order["shipping_status"] != "not_shipped":
            return {
                "success": False,
                "message": "Don hang da giao cho van chuyen, khong the huy."
            }

        # 3. Kiem tra operation_id da ton tai
        cursor.execute(
            "SELECT * FROM operations WHERE operation_id = ?",
            (operation_id,)
        )
        existing_operation = cursor.fetchone()

        if existing_operation is not None:
            return {
                "success": False,
                "message": "Thao tac nay da duoc thuc hien hoac dang ton tai.",
                "operation_id": operation_id
            }

        # 4. Tao ban ghi thao tac
        cursor.execute("""
            INSERT INTO operations (
                operation_id,
                order_id,
                action,
                status
            )
            VALUES (?, ?, ?, ?)
        """, (
            operation_id,
            order_id,
            "cancel_order",
            "processing"
        ))

        # 5. Cap nhat trang thai don hang
        cursor.execute("""
            UPDATE orders
            SET status = ?
            WHERE order_id = ?
              AND status IN ('pending', 'processing')
              AND payment_status = 'paid'
              AND shipping_status = 'not_shipped'
        """, ("cancelled", order_id))

        if cursor.rowcount != 1:
            raise Exception("Khong the cap nhat trang thai don hang.")

        # 6. Tao yeu cau hoan tien
        cursor.execute("""
            INSERT INTO refund_requests (
                order_id,
                operation_id,
                amount,
                status
            )
            VALUES (?, ?, ?, ?)
        """, (
            order_id,
            operation_id,
            order["total_amount"],
            "pending"
        ))

        # 7. Cap nhat trang thai thao tac
        cursor.execute("""
            UPDATE operations
            SET status = ?,
                result = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE operation_id = ?
        """, (
            "completed",
            "Don hang da huy va tao yeu cau hoan tien.",
            operation_id
        ))

        conn.commit()

        return {
            "success": True,
            "message": "Huy don hang va tao yeu cau hoan tien thanh cong.",
            "operation_id": operation_id,
            "order_id": order_id,
            "refund_amount": order["total_amount"]
        }

    except Exception as e:
        conn.rollback()
        return {
            "success": False,
            "message": str(e)
        }

    finally:
        conn.close()
