import os
from flask import Flask, request, jsonify, send_from_directory
from backend.order_tracker import OrderTracker
from backend.in_memory_storage import InMemoryStorage

app = Flask(__name__, static_folder='../frontend')
in_memory_storage = InMemoryStorage()
order_tracker = OrderTracker(in_memory_storage)


@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)


# 1. CREATE ORDER
@app.route('/api/orders', methods=['POST'])
def add_order_api():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request body."}), 400

    try:
        order = order_tracker.add_order(
            order_id=data.get("order_id"),
            item_name=data.get("item_name"),
            quantity=data.get("quantity"),
            customer_id=data.get("customer_id"),
            status=data.get("status", "pending")
        )

    except ValueError as error:
        message = str(error)

        if message.startswith("Order with ID '") and message.endswith(" already exists."):
            return jsonify({"error": message}), 409

        return jsonify({"error": message}), 400

    return jsonify(order), 201


# 2. GET ORDER BY ID
@app.route('/api/orders/<string:order_id>', methods=['GET'])
def get_order_api(order_id):
    order = order_tracker.get_order_by_id(order_id)

    if order is None:
        return jsonify({
            "error": f"Order with ID '{order_id}' not found."
        }), 404

    return jsonify(order), 200


# 3. UPDATE ORDER STATUS
@app.route('/api/orders/<string:order_id>', methods=['PUT'])
@app.route('/api/orders/<string:order_id>/status', methods=['PUT'])
def update_order_status_api(order_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request body."}), 400

    try:
        updated_order = order_tracker.update_order_status(
            order_id,
            data.get("new_status")
        )

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except KeyError as error:
        return jsonify({"error": str(error)}), 404

    return jsonify(updated_order), 200


# 4. LIST ALL ORDERS OR FILTER BY STATUS
@app.route('/api/orders', methods=['GET'])
def list_orders_api():

    if "status" in request.args:
        try:
            orders = order_tracker.list_orders_by_status(
                request.args.get("status")
            )

        except ValueError as error:
            return jsonify({"error": str(error)}), 400

    else:
        orders = order_tracker.list_all_orders()

    return jsonify(orders), 200


if __name__ == '__main__':
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "true").lower() == "true"
    )
