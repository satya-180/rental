-- Vehicle Rental System - Database Schema

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    email       TEXT UNIQUE NOT NULL,
    phone       TEXT NOT NULL,
    license_no  TEXT UNIQUE NOT NULL,
    created_at  TEXT DEFAULT (DATE('now'))
);

CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    make         TEXT NOT NULL,
    model        TEXT NOT NULL,
    year         INTEGER NOT NULL,
    type         TEXT NOT NULL CHECK(type IN ('Car', 'Bike', 'SUV', 'Van', 'Truck')),
    rate_per_day REAL NOT NULL,
    status       TEXT DEFAULT 'Available' CHECK(status IN ('Available', 'Rented', 'Maintenance'))
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id  INTEGER NOT NULL,
    vehicle_id   INTEGER NOT NULL,
    start_date   TEXT NOT NULL,
    end_date     TEXT NOT NULL,
    total_amount REAL,
    status       TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Completed', 'Cancelled')),
    created_at   TEXT DEFAULT (DATE('now')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (vehicle_id)  REFERENCES vehicles(vehicle_id)
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id   INTEGER NOT NULL,
    amount       REAL NOT NULL,
    payment_date TEXT DEFAULT (DATE('now')),
    method       TEXT CHECK(method IN ('Cash', 'Card', 'UPI')),
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
);

-- Sample seed data
INSERT OR IGNORE INTO vehicles (make, model, year, type, rate_per_day, status) VALUES
    ('Maruti', 'Swift', 2021, 'Car', 800, 'Available'),
    ('Honda', 'Activa', 2022, 'Bike', 300, 'Available'),
    ('Mahindra', 'Scorpio', 2020, 'SUV', 1500, 'Available'),
    ('Toyota', 'Innova', 2019, 'Van', 2000, 'Available'),
    ('Tata', 'Nexon', 2023, 'Car', 1100, 'Available');
