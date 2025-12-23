import sqlite3
import os
import secrets

DB_NAME = 'parking.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database if it doesn't exist."""
    if not os.path.exists(DB_NAME):
        conn = get_db_connection()
        cursor = conn.cursor()

        # Vehicles table: Each vehicle can have only one active slot
        cursor.execute("""
            CREATE TABLE vehicles (
                vehicle_number TEXT PRIMARY KEY,
                has_ticket INTEGER,
                slot_id TEXT UNIQUE,  -- Prevent multiple vehicles using same slot
                entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                car_type TEXT CHECK(car_type IN ('Hatchback', 'Sedan', 'SUV'))
            )
        """)

        # Slots table: Each slot knows its type and availability
        cursor.execute("""
            CREATE TABLE slots (
                slot_id TEXT PRIMARY KEY,
                floor TEXT,
                x INTEGER,
                y INTEGER,
                type TEXT,
                is_available INTEGER DEFAULT 1
            )
        """)

        # Tickets table: Stores secret movie ticket keys
        cursor.execute("""
            CREATE TABLE tickets (
                ticket_id TEXT PRIMARY KEY,
                is_valid INTEGER DEFAULT 1
            )
        """)

        # Pre-fill slots for B1, B2, B3
        for floor, slot_type in [('B1', 'Movie'), ('B2', 'General'), ('B3', 'General')]:
            for i in range(1, 17):  # 1 to 16 (8 rows, 2 columns)
                x = (i - 1) % 8      # x is 0 to 7 (row index)
                y = 0 if i <= 8 else 1  # first 8 slots are column 1, next 8 are column 2
                slot_id = f"{floor}-{i}"
                cursor.execute("""
                    INSERT INTO slots (slot_id, floor, x, y, type)
                    VALUES (?, ?, ?, ?, ?)
                """, (slot_id, floor, x, y, slot_type))

        conn.commit()
        conn.close()


def generate_ticket_key():
    """Generates a new unique movie ticket key and stores it in DB."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Ensure uniqueness
    while True:
        new_key = secrets.token_urlsafe(8)  # 8-byte random key
        cursor.execute("SELECT 1 FROM tickets WHERE ticket_id = ?", (new_key,))
        if not cursor.fetchone():
            break

    cursor.execute("INSERT INTO tickets (ticket_id, is_valid) VALUES (?, 1)", (new_key,))
    conn.commit()
    conn.close()
    return new_key


def validate_and_use_ticket(ticket_id: str) -> bool:
    """
    Validates a movie ticket key.
    If valid, marks it as used (is_valid = 0) and returns True.
    Otherwise returns False.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT is_valid FROM tickets WHERE ticket_id = ?", (ticket_id,))
    ticket = cursor.fetchone()

    if ticket and ticket["is_valid"] == 1:
        cursor.execute("UPDATE tickets SET is_valid = 0 WHERE ticket_id = ?", (ticket_id,))
        conn.commit()
        conn.close()
        return True

    conn.close()
    return False


# Initialize DB on first run
init_db()