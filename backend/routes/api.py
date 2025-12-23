from flask import Blueprint, request, jsonify
from db import get_db_connection, generate_ticket_key, validate_and_use_ticket
from datetime import datetime


api_bp = Blueprint('api', __name__)

def find_valid_slot(vehicle_type, floor, car_type, cursor):
    """
    Finds a valid slot for a car type on the specified floor.

    - Hatchback → nearest available
    - Sedan/SUV → avoid adjacency with another Sedan/SUV
    """

    cursor.execute("""
        SELECT slot_id
        FROM slots
        WHERE floor = ? AND type = ? AND is_available = 1
        ORDER BY CAST(SUBSTR(slot_id, INSTR(slot_id,'-')+1) AS INTEGER)
    """, (floor, vehicle_type))
    available = [row["slot_id"] for row in cursor.fetchall()]
    if not available:
        return None

    # --- Hatchback simple rule ---
    if car_type.lower() == "hatchback":
        return available[0]

    # --- Sedan / SUV adjacency check ---
    for slot_id in available:
        slot_num = int(slot_id.split('-')[1])

        # find neighbors like B2-2, B2-4 for B2-3
        neighbor_ids = []
        for n in [slot_num - 1, slot_num + 1]:
            if 1 <= n <= 16:
                neighbor_ids.append(f"{floor}-{n}")

        # check if any neighbor has SUV/Sedan already
        conflict = False
        for n_id in neighbor_ids:
            cursor.execute("SELECT car_type FROM vehicles WHERE slot_id = ?", (n_id,))
            res = cursor.fetchone()
            if res and res["car_type"].lower() in ["sedan", "suv"]:
                conflict = True
                break

        if not conflict:
            return slot_id  # ✅ suitable place found

    # if no non-conflicting slot, just give first free
    return available[0]


def find_nearest_slot(vehicle_type, car_type):
    """
    Chooses floor and calls find_valid_slot() accordingly.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    preferred_floors = ["B1"] if vehicle_type == "Movie" else ["B2", "B3"]

    for floor in preferred_floors:
        slot_id = find_valid_slot(vehicle_type, floor, car_type, cursor)
        if slot_id:
            conn.close()
            return slot_id

    conn.close()
    return None



# =========================
# 🎟 Ticket Endpoints
# =========================

@api_bp.route("/generate-ticket", methods=["POST"])
def generate_ticket():
    """Admin: generate a new unique movie ticket key"""
    new_key = generate_ticket_key()
    return jsonify({"ticket_id": new_key})


@api_bp.route("/validate-ticket", methods=["POST"])
def validate_ticket():
    """Check if a ticket key is valid and mark as used"""
    data = request.get_json()
    ticket_id = data.get("ticket_id")

    if not ticket_id:
        return jsonify({"success": False, "message": "Ticket ID is required"}), 400

    if validate_and_use_ticket(ticket_id):
        return jsonify({"success": True, "message": "Ticket validated successfully"})
    else:
        return jsonify({"success": False, "message": "Invalid or already used ticket"}), 400
    

# =========================
# 🚗 Slot Assignment
# =========================
@api_bp.route('/assign-slot', methods=['POST'])
def assign_slot():
    data = request.json
    vehicle_number = data.get('vehicle_number')
    has_ticket = bool(data.get('has_ticket'))
    car_type = data.get('car_type')
    ticket_id = data.get('ticket_id')  # ⬅️ New

    if not vehicle_number:
        return jsonify({"message": "Vehicle number is required."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if vehicle already has an active slot
    cursor.execute("SELECT slot_id, entry_time FROM vehicles WHERE vehicle_number = ?", (vehicle_number,))
    existing = cursor.fetchone()
    if existing:
        location = existing['slot_id']
        entry_time = existing['entry_time']
        conn.close()
        return jsonify({
            "message": f"Your parking is already present at {location} since {entry_time}."
        }), 409

    # 🎟 If movie parking, require valid ticket
    if has_ticket:
        if not ticket_id or not validate_and_use_ticket(ticket_id):
            conn.close()
            return jsonify({"message": "Invalid or missing movie ticket."}), 400

    vehicle_type = "Movie" if has_ticket else "General"
    
    preferred_floors = ["B1"] if vehicle_type == "Movie" else ["B2", "B3"]

    slot_id = None
    for floor in preferred_floors:
        slot_id = find_valid_slot(vehicle_type, floor, car_type, cursor)
        if slot_id:
            break

    if not slot_id:
        conn.close()
        return jsonify({"message": "No available slots."}), 400

    # Generate current entry time in "Aug 08, 2025 03:45 PM" format
    entry_time = datetime.now().strftime("%b %d, %Y %I:%M %p")

    # Reserve slot + insert vehicle record
    cursor.execute("UPDATE slots SET is_available = 0 WHERE slot_id = ?", (slot_id,))
    cursor.execute("""
        INSERT INTO vehicles (vehicle_number, has_ticket, slot_id, entry_time, car_type)
        VALUES (?, ?, ?, ?, ?)
    """, (vehicle_number, int(has_ticket), slot_id, entry_time, car_type))

    conn.commit()
    conn.close()

    return jsonify({
        "vehicle_number": vehicle_number,
        "slot_id": slot_id,
        "floor": slot_id.split("-")[0],
        "color": "blue" if has_ticket else "red",
        "entry_time": entry_time,
        "car_type": car_type
    })

# =========================
# 📋 Slot APIs
# =========================
@api_bp.route('/slots', methods=['GET'])
def get_all_slots():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM slots")
    slots = cursor.fetchall()
    conn.close()

    return jsonify([
        {
            "slot_id": row["slot_id"],
            "floor": row["floor"],
            "type": row["type"],
            "is_available": row["is_available"]
        }
        for row in slots
    ])

@api_bp.route("/get-parking", methods=["POST"])
def get_parking():
    data = request.get_json()
    vehicle_number = data.get("vehicle_number")

    if not vehicle_number:
        return jsonify({"success": False, "message": "Vehicle number required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT v.vehicle_number, v.slot_id, s.floor, s.type, v.entry_time, v.car_type
        FROM vehicles v
        JOIN slots s ON v.slot_id = s.slot_id
        WHERE v.vehicle_number = ?
    """, (vehicle_number,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return jsonify({"success": False, "message": "No active parking found"}), 404

    return jsonify({
        "vehicle_number": row["vehicle_number"],
        "slot_id": row["slot_id"],
        "floor": row["floor"],
        "type": row["type"],
        "entry_time": row["entry_time"],
        "car_type": row["car_type"]
    })

@api_bp.route("/checkout", methods=["POST"])
def checkout():
    data = request.get_json()
    vehicle_number = data.get("vehicle_number")

    if not vehicle_number:
        return jsonify({"success": False, "message": "Vehicle number required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Find vehicle’s slot
    cursor.execute("SELECT slot_id FROM vehicles WHERE vehicle_number = ?", (vehicle_number,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return jsonify({"success": False, "message": "No active parking found"}), 404

    slot_id = row["slot_id"]

    try:
        # Free slot
        cursor.execute("UPDATE slots SET is_available = 1 WHERE slot_id = ?", (slot_id,))
        # Remove vehicle entry
        cursor.execute("DELETE FROM vehicles WHERE vehicle_number = ?", (vehicle_number,))

        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": f"Vehicle {vehicle_number} has checked out from slot {slot_id}."})

    except Exception as e:
        conn.rollback()
        conn.close()
        print("Checkout error:", e)
        return jsonify({"success": False, "message": "Internal server error"}), 500
