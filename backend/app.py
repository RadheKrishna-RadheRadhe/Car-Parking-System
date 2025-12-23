from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from routes.api import api_bp  # assuming you already have this
from db import get_db_connection
import secrets

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

app.register_blueprint(api_bp, url_prefix='/api')

# Serve frontend
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

# Serve other frontend files (dashboard.html, JS, CSS, etc.)
@app.route('/<path:path>')
def serve_file(path):
    return send_from_directory('frontend', path)

@app.route('/api/cancel', methods=['POST'])
def cancel_parking():
    data = request.get_json()
    vehicle_number = data.get("vehicle_number")
    slot_id = data.get("slot_id")
    reason = data.get("reason")

    if not (vehicle_number and slot_id and reason):
        return jsonify({"success": False, "message": "Missing fields"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check slot availability
        cursor.execute("SELECT is_available FROM slots WHERE slot_id = ?", (slot_id,))
        row = cursor.fetchone()

        if not row:
            return jsonify({"success": False, "message": "Slot not found"}), 404
        if row["is_available"]:
            return jsonify({"success": False, "message": "Slot already released"}), 400

        # Log cancellation
        cursor.execute("""
            INSERT INTO cancellations (vehicle_number, slot_id, reason)
            VALUES (?, ?, ?)
        """, (vehicle_number, slot_id, reason))

        # Mark slot as available again
        cursor.execute("""
            UPDATE slots SET is_available = 1 WHERE slot_id = ?
        """, (slot_id,))

        conn.commit()
        conn.close()

        return jsonify({"success": True})
    except Exception as e:
        print("Error in cancel:", e)
        return jsonify({"success": False, "message": "Internal server error"}), 500

# --- Get all slots with vehicle info ---
@app.route("/api/get-all-slots", methods=["GET"])
def get_all_slots():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.slot_id, s.floor, s.x, s.y, s.type, s.is_available, v.vehicle_number
        FROM slots s
        LEFT JOIN vehicles v ON s.slot_id = v.slot_id
        ORDER BY s.floor, s.slot_id
    """)
    slots = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(slots), 200

# --- Generate new ticket key ---
@app.route("/api/generate-ticket", methods=["POST"])
def generate_ticket():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Generate unique 10-char key
    while True:
        new_key = secrets.token_hex(5).upper()
        cursor.execute("SELECT ticket_id FROM tickets WHERE ticket_id = ?", (new_key,))
        if not cursor.fetchone():
            break

    cursor.execute("INSERT INTO tickets (ticket_id, is_valid) VALUES (?, 1)", (new_key,))
    conn.commit()
    conn.close()

    return jsonify({"ticket_id": new_key}), 201

# --- View all tickets ---
@app.route("/api/get-tickets", methods=["GET"])
def get_tickets():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ticket_id, is_valid FROM tickets")
    tickets = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(tickets), 200

@app.route("/api/revoke-ticket", methods=["POST"])
def revoke_ticket():
    data = request.get_json()
    ticket_id = data.get("ticket_id")

    if not ticket_id:
        return jsonify({"message": "ticket_id is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT ticket_id, is_valid FROM tickets WHERE ticket_id = ?", (ticket_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return jsonify({"message": "Ticket not found"}), 404

    # Mark as invalid
    cursor.execute("UPDATE tickets SET is_valid = 0 WHERE ticket_id = ?", (ticket_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": f"Ticket {ticket_id} revoked successfully"}), 200


if __name__ == '__main__':
    app.run(debug=True)
