from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
import database as db

app = Flask(__name__)
app.secret_key = "rental_secret_key"

# Admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Initialize DB on startup
db.init_db()


# ─────────────────────────────────────────────
#  AUTH DECORATOR — Protects all routes
# ─────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please login first.", "danger")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────────
#  LOGIN / LOGOUT
# ─────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            flash("Welcome, Admin!", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("login"))


# ─────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────

@app.route("/")
@login_required
def index():
    stats = db.get_stats()
    return render_template("index.html", stats=stats)


# ─────────────────────────────────────────────
#  VEHICLES
# ─────────────────────────────────────────────

@app.route("/vehicles")
@login_required
def vehicles():
    all_vehicles = db.get_all_vehicles()
    return render_template("vehicles.html", vehicles=all_vehicles)


@app.route("/vehicles/add", methods=["POST"])
@login_required
def add_vehicle():
    make  = request.form["make"]
    model = request.form["model"]
    year  = request.form["year"]
    vtype = request.form["type"]
    rate  = request.form["rate_per_day"]
    db.add_vehicle(make, model, year, vtype, rate)
    flash("Vehicle added successfully!", "success")
    return redirect(url_for("vehicles"))


@app.route("/vehicles/delete/<int:vid>")
@login_required
def delete_vehicle(vid):
    db.delete_vehicle(vid)
    flash("Vehicle deleted.", "info")
    return redirect(url_for("vehicles"))


@app.route("/vehicles/status/<int:vid>/<status>")
@login_required
def change_vehicle_status(vid, status):
    db.update_vehicle_status(vid, status)
    flash(f"Vehicle status updated to {status}.", "success")
    return redirect(url_for("vehicles"))


# ─────────────────────────────────────────────
#  CUSTOMERS
# ─────────────────────────────────────────────

@app.route("/customers")
@login_required
def customers():
    all_customers = db.get_all_customers()
    return render_template("customers.html", customers=all_customers)


@app.route("/customers/add", methods=["POST"])
@login_required
def add_customer():
    name       = request.form["name"]
    email      = request.form["email"]
    phone      = request.form["phone"]
    license_no = request.form["license_no"]
    ok, msg = db.add_customer(name, email, phone, license_no)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("customers"))


@app.route("/customers/delete/<int:cid>")
@login_required
def delete_customer(cid):
    db.delete_customer(cid)
    flash("Customer deleted.", "info")
    return redirect(url_for("customers"))


# ─────────────────────────────────────────────
#  BOOKINGS
# ─────────────────────────────────────────────

@app.route("/bookings")
@login_required
def bookings():
    all_bookings   = db.get_all_bookings()
    all_customers  = db.get_all_customers()
    avail_vehicles = db.get_available_vehicles()
    return render_template(
        "bookings.html",
        bookings=all_bookings,
        customers=all_customers,
        vehicles=avail_vehicles
    )


@app.route("/bookings/add", methods=["POST"])
@login_required
def add_booking():
    customer_id = request.form["customer_id"]
    vehicle_id  = request.form["vehicle_id"]
    start_date  = request.form["start_date"]
    end_date    = request.form["end_date"]
    ok, msg = db.create_booking(customer_id, vehicle_id, start_date, end_date)
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("bookings"))


@app.route("/bookings/complete/<int:bid>")
@login_required
def complete_booking(bid):
    db.complete_booking(bid)
    flash("Booking marked as completed.", "success")
    return redirect(url_for("bookings"))


@app.route("/bookings/cancel/<int:bid>")
@login_required
def cancel_booking(bid):
    db.cancel_booking(bid)
    flash("Booking cancelled.", "info")
    return redirect(url_for("bookings"))


# ─────────────────────────────────────────────
#  PAYMENTS
# ─────────────────────────────────────────────

@app.route("/payments")
@login_required
def payments():
    all_payments = db.get_all_payments()
    all_bookings = db.get_all_bookings()
    return render_template("payments.html", payments=all_payments, bookings=all_bookings)


@app.route("/payments/add", methods=["POST"])
@login_required
def add_payment():
    booking_id = request.form["booking_id"]
    amount     = request.form["amount"]
    method     = request.form["method"]
    db.add_payment(booking_id, amount, method)
    flash("Payment recorded.", "success")
    return redirect(url_for("payments"))


if __name__ == "__main__":
    app.run(debug=True)
