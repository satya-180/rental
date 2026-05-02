import sqlite3
from datetime import datetime

DB_NAME = "rental.db"


def get_connection():
    """Create and return a DB connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Access columns by name like row['name']
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Run schema.sql to create tables if they don't exist."""
    conn = get_connection()
    with open("schema.sql", "r") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  CUSTOMERS
# ─────────────────────────────────────────────

def get_all_customers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM customers ORDER BY customer_id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_customer(name, email, phone, license_no):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO customers (name, email, phone, license_no) VALUES (?, ?, ?, ?)",
            (name, email, phone, license_no)
        )
        conn.commit()
        return True, "Customer added successfully."
    except sqlite3.IntegrityError as e:
        return False, f"Duplicate entry: {e}"
    finally:
        conn.close()


def delete_customer(customer_id):
    conn = get_connection()
    conn.execute("DELETE FROM customers WHERE customer_id = ?", (customer_id,))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  VEHICLES
# ─────────────────────────────────────────────

def get_all_vehicles():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM vehicles ORDER BY vehicle_id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_available_vehicles():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM vehicles WHERE status = 'Available'"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_vehicle(make, model, year, vtype, rate_per_day):
    conn = get_connection()
    conn.execute(
        "INSERT INTO vehicles (make, model, year, type, rate_per_day) VALUES (?, ?, ?, ?, ?)",
        (make, model, year, vtype, rate_per_day)
    )
    conn.commit()
    conn.close()


def update_vehicle_status(vehicle_id, status):
    conn = get_connection()
    conn.execute(
        "UPDATE vehicles SET status = ? WHERE vehicle_id = ?",
        (status, vehicle_id)
    )
    conn.commit()
    conn.close()


def delete_vehicle(vehicle_id):
    conn = get_connection()
    conn.execute("DELETE FROM vehicles WHERE vehicle_id = ?", (vehicle_id,))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  BOOKINGS
# ─────────────────────────────────────────────

def get_all_bookings():
    conn = get_connection()
    rows = conn.execute("""
        SELECT b.booking_id, c.name AS customer_name, v.make || ' ' || v.model AS vehicle,
               b.start_date, b.end_date, b.total_amount, b.status
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
        JOIN vehicles  v ON b.vehicle_id  = v.vehicle_id
        ORDER BY b.booking_id DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_booking(customer_id, vehicle_id, start_date, end_date):
    conn = get_connection()

    # Calculate number of days
    d1 = datetime.strptime(start_date, "%Y-%m-%d")
    d2 = datetime.strptime(end_date, "%Y-%m-%d")
    days = (d2 - d1).days
    if days <= 0:
        conn.close()
        return False, "End date must be after start date."

    # Get rate
    vehicle = conn.execute(
        "SELECT rate_per_day FROM vehicles WHERE vehicle_id = ?", (vehicle_id,)
    ).fetchone()
    if not vehicle:
        conn.close()
        return False, "Vehicle not found."

    total = days * vehicle["rate_per_day"]

    try:
        conn.execute(
            """INSERT INTO bookings (customer_id, vehicle_id, start_date, end_date, total_amount)
               VALUES (?, ?, ?, ?, ?)""",
            (customer_id, vehicle_id, start_date, end_date, total)
        )
        # Mark vehicle as Rented
        conn.execute(
            "UPDATE vehicles SET status = 'Rented' WHERE vehicle_id = ?", (vehicle_id,)
        )
        conn.commit()
        return True, f"Booking created. Total: ₹{total:.0f}"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def complete_booking(booking_id):
    """Mark booking as completed and free up the vehicle."""
    conn = get_connection()
    booking = conn.execute(
        "SELECT vehicle_id FROM bookings WHERE booking_id = ?", (booking_id,)
    ).fetchone()
    if booking:
        conn.execute(
            "UPDATE bookings SET status = 'Completed' WHERE booking_id = ?", (booking_id,)
        )
        conn.execute(
            "UPDATE vehicles SET status = 'Available' WHERE vehicle_id = ?",
            (booking["vehicle_id"],)
        )
        conn.commit()
    conn.close()


def cancel_booking(booking_id):
    conn = get_connection()
    booking = conn.execute(
        "SELECT vehicle_id FROM bookings WHERE booking_id = ?", (booking_id,)
    ).fetchone()
    if booking:
        conn.execute(
            "UPDATE bookings SET status = 'Cancelled' WHERE booking_id = ?", (booking_id,)
        )
        conn.execute(
            "UPDATE vehicles SET status = 'Available' WHERE vehicle_id = ?",
            (booking["vehicle_id"],)
        )
        conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  PAYMENTS
# ─────────────────────────────────────────────

def add_payment(booking_id, amount, method):
    conn = get_connection()
    conn.execute(
        "INSERT INTO payments (booking_id, amount, method) VALUES (?, ?, ?)",
        (booking_id, amount, method)
    )
    conn.commit()
    conn.close()


def get_all_payments():
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.payment_id, p.booking_id, c.name AS customer_name,
               p.amount, p.method, p.payment_date
        FROM payments p
        JOIN bookings  b ON p.booking_id  = b.booking_id
        JOIN customers c ON b.customer_id = c.customer_id
        ORDER BY p.payment_id DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─────────────────────────────────────────────
#  DASHBOARD STATS
# ─────────────────────────────────────────────

def get_stats():
    conn = get_connection()
    stats = {}
    stats["total_vehicles"]  = conn.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0]
    stats["available"]       = conn.execute("SELECT COUNT(*) FROM vehicles WHERE status='Available'").fetchone()[0]
    stats["rented"]          = conn.execute("SELECT COUNT(*) FROM vehicles WHERE status='Rented'").fetchone()[0]
    stats["total_customers"] = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    stats["active_bookings"] = conn.execute("SELECT COUNT(*) FROM bookings WHERE status='Active'").fetchone()[0]
    revenue = conn.execute("SELECT SUM(amount) FROM payments").fetchone()[0]
    stats["total_revenue"]   = revenue if revenue else 0
    conn.close()
    return stats
