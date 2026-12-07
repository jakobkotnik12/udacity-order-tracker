import pytest
from unittest.mock import Mock
from ..order_tracker import OrderTracker

# --- Fixtures for Unit Tests ---

@pytest.fixture
def mock_storage():
    """
    Provides a mock storage object for tests.
    This mock will be configured to simulate various storage behaviors.
    """
    mock = Mock()
    # By default, mock get_order to return None (no order found)
    mock.get_order.return_value = None
    # By default, mock get_all_orders to return an empty dict
    mock.get_all_orders.return_value = {}
    return mock

@pytest.fixture
def order_tracker(mock_storage):
    """
    Provides an OrderTracker instance initialized with the mock_storage.
    """
    return OrderTracker(mock_storage)

#
# --- TODO: add test functions below this line ---
#
def test_add_order_successfully(order_tracker, mock_storage):
    """Tests adding a new order with default 'pending' status."""
    order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")
    # We expect save_order to be called once
    mock_storage.save_order.assert_called_once()

def test_add_order_raises_error_if_exists(order_tracker, mock_storage):
    """Tests that adding an order with a duplicate ID raises a ValueError."""
    # Simulate that the storage finds an existing order
    mock_storage.get_order.return_value = {"order_id": "ORD_EXISTING"}

    with pytest.raises(ValueError, match="Order with ID 'ORD_EXISTING' already exists."):
        order_tracker.add_order("ORD_EXISTING", "New Item", 1, "CUST001")


def test_add_order_with_explicit_status(order_tracker, mock_storage):
    """Tests adding an order with an explicit status."""

    order_tracker.add_order(
        "ORD002",
        "Mouse",
        2,
        "CUST002",
        status="shipped"
    )

    expected_order = {
        "order_id": "ORD002",
        "item_name": "Mouse",
        "quantity": 2,
        "customer_id": "CUST002",
        "status": "shipped"
    }

    mock_storage.save_order.assert_called_once_with("ORD002", expected_order)

def test_add_order_raises_error_if_quantity_is_not_positive(order_tracker, mock_storage):
    """Tests that an order with quantity zero is rejected."""

    with pytest.raises(
        ValueError,
        match="Quantity must be a positive integer."
    ):
        order_tracker.add_order(
            "ORD003",
            "Keyboard",
            0,
            "CUST003"
        )

    mock_storage.save_order.assert_not_called()

def test_add_order_raises_error_if_order_id_is_empty(order_tracker, mock_storage):
    """Tests that an empty order ID is rejected."""

    with pytest.raises(ValueError, match="Order ID cannot be empty."):
        order_tracker.add_order("", "Laptop", 1, "CUST001")

    mock_storage.save_order.assert_not_called()

def test_add_order_raises_error_if_item_name_is_empty(order_tracker, mock_storage):
    """Tests that an empty item name is rejected."""

    with pytest.raises(ValueError, match="Item name cannot be empty."):
        order_tracker.add_order("ORD004", "", 1, "CUST004")

    mock_storage.save_order.assert_not_called()

def test_add_order_raises_error_if_customer_id_is_empty(order_tracker, mock_storage):
    """Tests that an empty customer ID is rejected."""

    with pytest.raises(ValueError, match="Customer ID cannot be empty."):
        order_tracker.add_order("ORD005", "Monitor", 1, "")

    mock_storage.save_order.assert_not_called()

def test_add_order_raises_error_if_status_is_invalid(order_tracker, mock_storage):
    """Tests that an invalid initial status is rejected."""

    with pytest.raises(ValueError, match="Invalid order status."):
        order_tracker.add_order(
            "ORD006",
            "Keyboard",
            1,
            "CUST006",
            status="unknown"
        )

    mock_storage.save_order.assert_not_called()

def test_add_order_uses_pending_status_by_default(order_tracker, mock_storage):
    """Tests that new orders have pending status by default."""

    order_tracker.add_order("ORD007", "Tablet", 1, "CUST007")

    expected_order = {
        "order_id": "ORD007",
        "item_name": "Tablet",
        "quantity": 1,
        "customer_id": "CUST007",
        "status": "pending"
    }

    mock_storage.save_order.assert_called_once_with("ORD007", expected_order)


def test_get_order_by_id_successfully(order_tracker, mock_storage):
    """Tests retrieving an existing order by its ID."""

    expected_order = {
        "order_id": "ORD001",
        "item_name": "Laptop",
        "quantity": 1,
        "customer_id": "CUST001",
        "status": "pending"
    }

    mock_storage.get_order.return_value = expected_order

    result = order_tracker.get_order_by_id("ORD001")

    assert result == expected_order
    mock_storage.get_order.assert_called_once_with("ORD001")


def test_get_order_by_id_returns_none_if_not_found(order_tracker, mock_storage):
    """Tests that None is returned when an order does not exist."""

    mock_storage.get_order.return_value = None

    result = order_tracker.get_order_by_id("NONEXISTENT")

    assert result is None
    mock_storage.get_order.assert_called_once_with("NONEXISTENT")


def test_get_order_by_id_raises_error_if_id_is_empty(order_tracker, mock_storage):
    """Tests that an empty order ID raises a ValueError."""

    with pytest.raises(ValueError, match="Order ID cannot be empty."):
        order_tracker.get_order_by_id("")

    mock_storage.get_order.assert_not_called()


def test_update_order_status_successfully(order_tracker, mock_storage):
    """Tests updating an existing order from pending to shipped."""

    existing_order = {
        "order_id": "ORD001",
        "item_name": "Laptop",
        "quantity": 1,
        "customer_id": "CUST001",
        "status": "pending"
    }

    mock_storage.get_order.return_value = existing_order

    updated_order = existing_order.copy()
    updated_order["status"] = "shipped"

    order_tracker.update_order_status("ORD001", "shipped")

    mock_storage.get_order.assert_called_once_with("ORD001")
    mock_storage.save_order.assert_called_once_with("ORD001", updated_order)

    # The original order should remain unchanged
    assert existing_order["status"] == "pending"


def test_update_order_status_raises_error_if_status_is_invalid(order_tracker, mock_storage):
    """Tests that an invalid status is rejected before accessing storage."""

    with pytest.raises(ValueError, match=r"Invalid order status\."):
        order_tracker.update_order_status("ORD001", "unknown")

    mock_storage.get_order.assert_not_called()
    mock_storage.save_order.assert_not_called()


def test_update_order_status_raises_error_if_order_does_not_exist(order_tracker, mock_storage):
    """Tests updating an order that does not exist."""

    mock_storage.get_order.return_value = None

    with pytest.raises(
        KeyError,
        match="Order with ID 'ORD404' does not exist."
    ):
        order_tracker.update_order_status("ORD404", "shipped")

    mock_storage.get_order.assert_called_once_with("ORD404")
    mock_storage.save_order.assert_not_called()


def test_update_order_status_raises_error_if_order_id_is_empty(order_tracker, mock_storage):
    """Tests that an empty order ID is rejected."""

    with pytest.raises(ValueError, match=r"Order ID cannot be empty\."):
        order_tracker.update_order_status("", "shipped")

    mock_storage.get_order.assert_not_called()
    mock_storage.save_order.assert_not_called()


def test_list_all_orders_returns_empty_list(order_tracker, mock_storage):
    """Tests that an empty storage returns an empty list."""

    mock_storage.get_all_orders.return_value = {}

    result = order_tracker.list_all_orders()

    assert result == []
    mock_storage.get_all_orders.assert_called_once()


def test_list_all_orders_returns_all_orders(order_tracker, mock_storage):
    """Tests that all stored orders are returned as a list."""

    expected_orders = {
        "ORD001": {
            "order_id": "ORD001",
            "item_name": "Laptop",
            "quantity": 1,
            "customer_id": "CUST001",
            "status": "pending"
        },
        "ORD002": {
            "order_id": "ORD002",
            "item_name": "Mouse",
            "quantity": 2,
            "customer_id": "CUST002",
            "status": "shipped"
        }
    }

    mock_storage.get_all_orders.return_value = expected_orders

    result = order_tracker.list_all_orders()

    assert isinstance(result, list)
    assert {
        order["order_id"]: order for order in result
    } == expected_orders

    mock_storage.get_all_orders.assert_called_once()


def test_list_orders_by_status_returns_matching_orders(order_tracker, mock_storage):
    """Tests that only orders matching the requested status are returned."""

    pending_order_1 = {
        "order_id": "ORD001",
        "item_name": "Laptop",
        "quantity": 1,
        "customer_id": "CUST001",
        "status": "pending"
    }

    shipped_order = {
        "order_id": "ORD002",
        "item_name": "Mouse",
        "quantity": 2,
        "customer_id": "CUST002",
        "status": "shipped"
    }

    pending_order_2 = {
        "order_id": "ORD003",
        "item_name": "Keyboard",
        "quantity": 1,
        "customer_id": "CUST003",
        "status": "pending"
    }

    mock_storage.get_all_orders.return_value = {
        "ORD001": pending_order_1,
        "ORD002": shipped_order,
        "ORD003": pending_order_2
    }

    result = order_tracker.list_orders_by_status("pending")

    expected_orders = {
        "ORD001": pending_order_1,
        "ORD003": pending_order_2
    }

    assert len(result) == 2
    assert {
        order["order_id"]: order for order in result
    } == expected_orders

    mock_storage.get_all_orders.assert_called_once()


def test_list_orders_by_status_returns_empty_list_if_no_matches(order_tracker, mock_storage):
    """Tests that an empty list is returned when no orders match."""

    mock_storage.get_all_orders.return_value = {
        "ORD001": {
            "order_id": "ORD001",
            "item_name": "Laptop",
            "quantity": 1,
            "customer_id": "CUST001",
            "status": "shipped"
        }
    }

    result = order_tracker.list_orders_by_status("pending")

    assert result == []
    mock_storage.get_all_orders.assert_called_once()


def test_list_orders_by_status_returns_empty_list_if_storage_is_empty(order_tracker, mock_storage):
    """Tests filtering when there are no orders in storage."""

    mock_storage.get_all_orders.return_value = {}

    result = order_tracker.list_orders_by_status("pending")

    assert result == []
    mock_storage.get_all_orders.assert_called_once()


def test_list_orders_by_status_raises_error_if_status_is_empty(order_tracker, mock_storage):
    """Tests that an empty status raises a ValueError."""

    with pytest.raises(ValueError, match="Invalid order status."):
        order_tracker.list_orders_by_status("")

    mock_storage.get_all_orders.assert_not_called()


def test_list_orders_by_status_raises_error_if_status_is_invalid(order_tracker, mock_storage):
    """Tests that an invalid status raises a ValueError."""

    with pytest.raises(ValueError, match="Invalid order status."):
        order_tracker.list_orders_by_status("unknown")

    mock_storage.get_all_orders.assert_not_called()
