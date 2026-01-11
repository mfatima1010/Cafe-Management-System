from flask import Flask, request, jsonify
from tools import get_menu, place_order, update_order

app = Flask(__name__)

# Home Page
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to Café API!",
        "endpoints": {
            "get_menu": "GET /get-menu",
            "place_order": "POST /place-order",
            "update_order": "POST /update-order"
        }
    }), 200

# Endpoint 1: Get Menu
@app.route("/get-menu", methods=["GET"])
def get_menu_endpoint():
    try:
        menu = get_menu()
        return jsonify({
            "success": True,
            "menu": menu
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# Endpoint 2: Place Order
@app.route("/place-order", methods=["POST"])
def place_order_endpoint():
    print("HEADERS:", request.headers)
    print("RAW DATA:", request.data)
    print("JSON:", request.json)

    try:
        data = request.get_json()

        # Handle Retell AI format: {"call": {...}, "name": "place_order", "args": {...}}
        payload = data["args"]

        items = payload.get("items")
        delivery_address = payload.get("delivery_address")

        if not items or not delivery_address:
            return jsonify({
                "success": False,
                "error": "items and delivery_address are required"
            }), 400

        result = place_order(items, delivery_address)

        return jsonify({
            "success": True,
            "message": result
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# Endpoint 3: Update Order
@app.route("/update-order", methods=["POST"])
def update_order_endpoint():
    print("HEADERS:", request.headers)
    print("RAW DATA:", request.data)
    print("JSON:", request.json)

    try:
        data = request.get_json()

        # Handle Retell AI format: {"call": {...}, "name": "update_order", "args": {...}}
        payload = data["args"]

        order_id = payload.get("order_id")
        items = payload.get("items")
        delivery_address = payload.get("delivery_address")

        if not order_id or not items or not delivery_address:
            return jsonify({
                "success": False,
                "error": "order_id, items and delivery_address are required"
            }), 400

        result = update_order(order_id, items, delivery_address)

        return jsonify({
            "success": True,
            "message": result
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500



# Start the Flask server
if __name__ == "__main__":
    app.run(debug=True)
