# This module contains the OrderTracker class, which encapsulates the core
# business logic for managing orders.

class OrderTracker:
    """
    Manages customer orders, providing functionalities to add, update,
    and retrieve order information.
    """
    def __init__(self, storage):
        required_methods = ['save_order', 'get_order', 'get_all_orders']
        for method in required_methods:
            if not hasattr(storage, method) or not callable(getattr(storage, method)):
                raise TypeError(f"Storage object must implement a callable '{method}' method.")
        self.storage = storage

    def add_order(self, order_id: str, item_name: str, quantity: int, customer_id: str, status: str = "pending"):
        # Validate customer_id
        if not isinstance(customer_id, str) or not customer_id.strip():
            raise ValueError("Customer ID cannot be empty.")

        #Validate order_id
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("Order ID cannot be empty.")

        # Validate status
        valid_statuses = [
            "pending",
            "processing",
            "shipped",
            "delivered",
            "cancelled"
        ]

        if status not in valid_statuses:
            raise ValueError("Invalid order status.")
        # Validate item_name
        if not isinstance(item_name, str) or not item_name.strip():
            raise ValueError("Item name cannot be empty.")
        # 1. Validate quantity
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
        # 2. Check if the order already exists
        existing_order = self.storage.get_order(order_id)

        if existing_order is not None:
            raise ValueError(
                f"Order with ID '{order_id}' already exists."
            )
        # 3. Create the order dictionary
        order = {
            "order_id": order_id,
            "item_name": item_name,
            "quantity": quantity,
            "customer_id": customer_id,
            "status": status
        }

        # 4. Save the order
        self.storage.save_order(order_id, order)

        return order


    def get_order_by_id(self, order_id: str):
        # Validate order_id
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("Order ID cannot be empty.")

        # Retrieve order from storage
        return self.storage.get_order(order_id)

    def update_order_status(self, order_id: str, new_status: str):
        # 1. Validate order_id
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("Order ID cannot be empty.")

        # 2. Validate new_status
        valid_statuses = [
            "pending",
            "processing",
            "shipped",
            "delivered",
            "cancelled"
        ]

        if new_status not in valid_statuses:
            raise ValueError("Invalid order status.")

        # 3. Retrieve the existing order
        existing_order = self.storage.get_order(order_id)

        if existing_order is None:
            raise KeyError(
                f"Order with ID '{order_id}' does not exist."
            )

        # 4. Create a copy and update its status
        updated_order = existing_order.copy()
        updated_order["status"] = new_status

        # 5. Save the updated order
        self.storage.save_order(order_id, updated_order)

        return updated_order


    def list_all_orders(self):
        # Retrieve all orders from storage
        orders = self.storage.get_all_orders()

        # Convert the dictionary values into a list
        return list(orders.values())

    def list_orders_by_status(self, status: str):
        # 1. Validate status
        valid_statuses = [
            "pending",
            "processing",
            "shipped",
            "delivered",
            "cancelled"
        ]

        if not isinstance(status, str) or status not in valid_statuses:
            raise ValueError("Invalid order status.")

        # 2. Retrieve all orders from storage
        orders = self.storage.get_all_orders()

        # 3. Filter orders by status
        filtered_orders = [
            order for order in orders.values()
            if order.get("status") == status
        ]

        # 4. Return filtered orders
        return filtered_orders
