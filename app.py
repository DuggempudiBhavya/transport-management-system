from flask import Flask, render_template, request, redirect, session, flash, url_for
import sqlite3
import re

app = Flask(__name__)
app.secret_key = "supersecretkey_change_me_in_production"

# ---------- DATABASE CONNECTION ----------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row  # This allows us to access columns by name
    return conn

# ---------- CREATE USERS TABLE ----------
conn = get_db()
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    regno TEXT,
    year TEXT,
    branch TEXT,
    buspass TEXT,
    route TEXT,
    stop TEXT,
    password TEXT
)
""")
conn.commit()
conn.close()

# ---------- CREATE BUS TABLE ----------
conn = get_db()
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS buses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_number TEXT,
    route TEXT,
    stops TEXT,
    fuel_per_day INTEGER,
    cost_per_liter INTEGER
)
""")
conn.commit()
conn.close()

# ---------- INSERT BUS DATA (RUN ONCE) ----------
conn = get_db()
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM buses")
count = cur.fetchone()[0]

if count == 0:
    buses_data = [
        ("VU-01", "Guntur – Vadlamudi", "Guntur, Pedakakani, Namburu, Vadlamudi", 35, 95),
        ("VU-02", "Tenali – Vadlamudi", "Tenali, Kollipara, Namburu, Vadlamudi", 32, 95),
        ("VU-03", "Chilakaluripet – Vadlamudi", "Chilakaluripet, Sattenapalli, Vadlamudi", 40, 95),
        ("VU-04", "Mangalagiri – Vadlamudi", "Mangalagiri, Tadepalli, Namburu, Vadlamudi", 30, 95),
        ("VU-05", "Amaravati – Vadlamudi", "Amaravati, Thullur, Namburu, Vadlamudi", 28, 95),
        ("VU-06", "Piduguralla – Vadlamudi", "Piduguralla, Sattenapalli, Vadlamudi", 45, 95),
        ("VU-07", "Repalle – Vadlamudi", "Repalle, Bapatla, Namburu, Vadlamudi", 38, 95),
        ("VU-08", "Bapatla – Vadlamudi", "Bapatla, Namburu, Vadlamudi", 34, 95),
        ("VU-09", "Narasaraopet – Vadlamudi", "Narasaraopet, Sattenapalli, Vadlamudi", 42, 95),
        ("VU-10", "Guntur City Circular", "RTC Bus Stand, Brodipet, Namburu, Vadlamudi", 33, 95)
    ]
    cur.executemany("""
        INSERT INTO buses (bus_number, route, stops, fuel_per_day, cost_per_liter)
        VALUES (?, ?, ?, ?, ?)
    """, buses_data)
    conn.commit()

conn.close()

# ---------- LOGIN ROUTE ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Basic Email Validation
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash("Invalid email format.", "danger")
            return redirect(url_for("login"))

        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()

        if not user:
            flash("This email is not registered.", "danger")
            return redirect(url_for("login"))

        if user["password"] != password:
            flash("Incorrect password.", "danger")
            return redirect(url_for("login"))

        session["user_id"] = user["id"]
        flash(f"Welcome back, {user['name']}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")

@app.route("/login_google")
def login_google():
    # Set a demo user session for Google login
    session["user_id"] = 1 
    session["user_name"] = "Google User (Vignan)"
    flash("Logged in with Google successfully!", "success")
    return redirect(url_for("dashboard"))

@app.route("/login_phone")
def login_phone():
    # Set a demo user session for phone login
    session["user_id"] = 1 # Assuming user 1 exists or use a dummy
    session["user_name"] = "Phone User (Demo)"
    flash("Logged in successfully via Mobile OTP!", "success")
    return redirect(url_for("dashboard"))

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("login"))

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id=?", (session["user_id"],))
    user = cur.fetchone()
    conn.close()

    if not user:
        session.clear()
        return redirect(url_for("login"))

    return render_template("dashboard.html", user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/forgot_password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email")
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()

        if user:
            flash("Reset link sent successfully to your email", "success")
        else:
            flash("Email not registered", "danger")
        return redirect(url_for("forgot_password"))

    return render_template("forgot_password.html")

@app.route("/tracking")
def tracking():
    if "user_id" not in session:
        flash("Please login first.", "warning")
        return redirect(url_for("login"))

    # Default demo bus info
    bus = {
        'bus_number': 'VU-01',
        'route': 'Guntur - Vadlamudi',
        'stops': 'Guntur, Tenali, Vadlamudi'
    }
    return render_template("tracking.html", bus=bus)
# ---------- REGISTER ROUTE ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        data = request.form
        password = data["password"]

        # Password rule
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$'

        if not re.match(pattern, password):
            flash("Password must contain at least 8 characters including uppercase, lowercase, number and special character.", "danger")
            return redirect(url_for("register"))

        conn = get_db()
        cur = conn.cursor()

        # Check duplicate email
        cur.execute("SELECT * FROM users WHERE email=?", (data["email"],))
        existing_user = cur.fetchone()

        if existing_user:
            conn.close()
            flash("This email is already registered.", "danger")
            return redirect(url_for("register"))

        cur.execute("""
        INSERT INTO users (name, email, regno, year, branch, buspass, route, stop, password)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["name"], data["email"], data["regno"], data["year"],
            data["branch"], data["buspass"], data["route"],
            data["stop"], password
        ))

        conn.commit()
        conn.close()

        flash("Account created successfully! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

# ---------- SEARCH BUS ----------
@app.route("/search_bus", methods=["POST"])
def search_bus():
    query = request.form.get("query", "").lower()

    conn = get_db()
    cur = conn.cursor()
    
    # Search by bus_number OR route/stops
    cur.execute("""
        SELECT bus_number, route, stops 
        FROM buses 
        WHERE LOWER(bus_number) LIKE ? OR LOWER(route) LIKE ? OR LOWER(stops) LIKE ?
    """, (f"%{query}%", f"%{query}%", f"%{query}%"))
    
    buses = cur.fetchall()
    conn.close()

    result = []
    for bus in buses:
        result.append({
            "bus_number": bus["bus_number"],
            "route": bus["route"],
            "stops": bus["stops"]
        })

    return {"buses": result}

# ---------- FUEL COST ----------
@app.route("/fuel_cost", methods=["GET"])
def fuel_cost():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT bus_number, fuel_per_day, cost_per_liter FROM buses")
    data = cur.fetchall()
    conn.close()

    result = []
    for bus in data:
        daily_cost = bus[1] * bus[2]
        monthly_cost = daily_cost * 30
        result.append({
            "bus_number": bus[0],
            "daily_cost": daily_cost,
            "monthly_cost": monthly_cost
        })

    return {"fuel": result}

@app.route("/suggest_email")
def suggest_email():
    query = request.args.get("q", "")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT email FROM users WHERE email LIKE ?", (query + "%",))
    results = cur.fetchall()
    conn.close()

    emails = [row[0] for row in results]

    return {"emails": emails}
if __name__ == "__main__":
    app.run(debug=True)