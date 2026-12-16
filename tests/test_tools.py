
from app.tools import get_order


def test_get_order_exists():
    result = get_order("DH001")

    assert result["success"] is True
    assert result["data"]["order_id"] == "DH001"
    assert result["data"]["customer_name"] == "Nguyen Van An"


def test_get_order_not_exists():
    result = get_order("DH999")

    assert result["success"] is False
    assert "Khong tim thay" in result["message"]
