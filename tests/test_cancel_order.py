
import pytest

from app import database
from app.database import get_connection
from app.tools import cancel_order


@pytest.fixture(autouse=True)
def setup_test_database(tmp_path, monkeypatch):
    """
    Tao database rieng cho moi bai kiem thu.
    Khong tac dong den database that.
    """

    test_db = tmp_path / "test_agent.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)

    database.init_db()

    conn = get_connection()
    cursor = conn.cursor()

    # Tao du lieu don hang mau
    orders = [
        ("DH001", "Nguyen Van An", "completed", "paid",
         "delivered", "Ha Noi", 1500000),

        ("DH002", "Tran Thi Binh", "pending", "paid",
         "not_shipped", "Hai Phong", 2500000),

        ("DH003", "Le Van Cuong", "processing", "paid",
         "not_shipped", "Da Nang", 3200000),

        ("DH004", "Pham Thi Dung", "shipping", "paid",
         "shipped", "Ho Chi Minh", 1800000),

        ("DH005", "Hoang Van Em", "pending", "unpaid",
         "not_shipped", "Ha Noi", 900000),
    ]

    cursor.executemany("""
        INSERT INTO orders (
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
    conn.close()


def test_cancel_order_success():
    result = cancel_order(
        order_id="DH002",
        operation_id="TEST_CANCEL_DH002",
        confirmed=True
    )

    assert result["success"] is True
    assert result["order_id"] == "DH002"

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT status FROM orders WHERE order_id = ?",
        ("DH002",)
    )

    order = cursor.fetchone()
    assert order["status"] == "cancelled"

    cursor.execute(
        "SELECT COUNT(*) FROM refund_requests WHERE operation_id = ?",
        ("TEST_CANCEL_DH002",)
    )

    assert cursor.fetchone()[0] == 1

    conn.close()


def test_cancel_order_unpaid():
    result = cancel_order(
        order_id="DH005",
        operation_id="TEST_CANCEL_DH005",
        confirmed=True
    )

    assert result["success"] is False
    assert "chua thanh toan" in result["message"]


def test_cancel_order_already_shipped():
    result = cancel_order(
        order_id="DH004",
        operation_id="TEST_CANCEL_DH004",
        confirmed=True
    )

    assert result["success"] is False
    assert "van chuyen" in result["message"]


def test_cancel_order_duplicate_operation():
    operation_id = "OP_DUPLICATE_001"

    # Lan thu nhat
    first_result = cancel_order(
        order_id="DH002",
        operation_id=operation_id,
        confirmed=True
    )

    assert first_result["success"] is True

    # Lan thu hai voi cung operation_id
    second_result = cancel_order(
        order_id="DH002",
        operation_id=operation_id,
        confirmed=True
    )

    assert second_result["success"] is False

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM refund_requests WHERE operation_id = ?",
        (operation_id,)
    )

    refund_count = cursor.fetchone()[0]

    conn.close()

    assert refund_count == 1


def test_cancel_order_database_consistency():
    operation_id = "OP_CONSISTENCY_001"

    result = cancel_order(
        order_id="DH003",
        operation_id=operation_id,
        confirmed=True
    )

    assert result["success"] is True

    conn = get_connection()
    cursor = conn.cursor()

    # Kiem tra trang thai don hang
    cursor.execute(
        "SELECT status FROM orders WHERE order_id = ?",
        ("DH003",)
    )

    order = cursor.fetchone()
    assert order["status"] == "cancelled"

    # Kiem tra trang thai thao tac
    cursor.execute(
        "SELECT status FROM operations WHERE operation_id = ?",
        (operation_id,)
    )

    operation = cursor.fetchone()
    assert operation["status"] == "completed"

    # Kiem tra yeu cau hoan tien
    cursor.execute(
        "SELECT COUNT(*) FROM refund_requests WHERE operation_id = ?",
        (operation_id,)
    )

    refund_count = cursor.fetchone()[0]

    conn.close()

    assert refund_count == 1
