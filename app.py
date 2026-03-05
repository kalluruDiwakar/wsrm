from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

DATABASE = "database.db"


# ---------------- DATABASE CONNECTION ----------------
def connect_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- HOME → DASHBOARD ----------------
@app.route("/")
def home():
    return redirect("/dashboard")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tools")
    total_tools = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM machines")
    total_machines = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM bookings")
    total_bookings = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_tools=total_tools,
        total_machines=total_machines,
        total_bookings=total_bookings
    )


# ---------------- VIEW MACHINES ----------------
@app.route("/machines")
def machines():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM machines")
    machines = cursor.fetchall()

    conn.close()

    return render_template("machines.html", machines=machines)


# ---------------- ADD MACHINE ----------------
@app.route("/add_machine", methods=["POST"])
def add_machine():

    machine_id = request.form["machine_id"]
    machine_name = request.form["machine_name"]
    purchase_date = request.form["purchase_date"]
    location = request.form["location"]
    last_maintenance = request.form["last_maintenance"]
    person_id = request.form["person_id"]

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO machines
    (machine_id, machine_name, purchase_date, location, last_maintenance, person_id)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (machine_id, machine_name, purchase_date, location, last_maintenance, person_id))

    conn.commit()
    conn.close()

    return redirect("/machines")


# ---------------- UPDATE MACHINE MAINTENANCE ----------------
@app.route("/update_machine", methods=["POST"])
def update_machine():

    machine_id = request.form["machine_id"]
    issue_type = request.form["issue_type"]
    description = request.form["description"]
    solution = request.form["solution"]

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO machine_logs
    (machine_id, issue_type, description, solution)
    VALUES (?, ?, ?, ?)
    """, (machine_id, issue_type, description, solution))

    cursor.execute("""
    UPDATE machines
    SET last_maintenance = DATE('now')
    WHERE machine_id = ?
    """, (machine_id,))

    conn.commit()
    conn.close()

    return redirect("/machines")


# ---------------- MACHINE DETAILS ----------------
@app.route("/machine_details/<machine_id>")
def machine_details(machine_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM machines WHERE machine_id=?",
        (machine_id,)
    )
    machine = cursor.fetchone()

    cursor.execute("""
    SELECT * FROM machine_logs
    WHERE machine_id=?
    ORDER BY log_time DESC
    """, (machine_id,))

    logs = cursor.fetchall()

    conn.close()

    return render_template(
        "machine_details.html",
        machine=machine,
        logs=logs
    )


# ---------------- VIEW TOOLS ----------------
@app.route("/tools")
def tools():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tools")
    tools = cursor.fetchall()

    conn.close()

    return render_template("tools.html", tools=tools)


# ---------------- ADD TOOL ----------------
@app.route("/add_tool", methods=["POST"])
def add_tool():

    tool_id = request.form["tool_id"]
    tool_name = request.form["tool_name"]
    category = request.form["category"]
    location = request.form["location"]
    quantity = request.form["quantity"]
    min_quantity = request.form["min_quantity"]
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
INSERT INTO tools
(tool_id, tool_name, category, location, quantity, min_quantity)
VALUES (?, ?, ?, ?, ?, ?)
""", (tool_id, tool_name, category, location, quantity, min_quantity))
    
    conn.commit()
    conn.close()

    return redirect("/tools")


# ---------------- UPDATE TOOL ----------------
@app.route("/update_tool", methods=["POST"])
def update_tool():

    tool_id = request.form["tool_id"]
    action = request.form["action"]
    quantity = int(request.form["quantity"])
    user_id = request.form["user_id"]

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT quantity FROM tools WHERE tool_id=?", (tool_id,))
    tool = cursor.fetchone()

    if not tool:
        conn.close()
        return "Tool does not exist"

    current_quantity = tool["quantity"]

    # ADD
    if action == "add":
        new_quantity = current_quantity + quantity

    # SUBTRACT
    elif action == "sub":

        if quantity > current_quantity:
            conn.close()
            return "Not enough tools available"

        new_quantity = current_quantity - quantity

    else:
        conn.close()
        return "Invalid action"

    cursor.execute(
        "UPDATE tools SET quantity=? WHERE tool_id=?",
        (new_quantity, tool_id)
    )

    cursor.execute("""
    INSERT INTO usage_logs (user_id, tool_id, action, quantity)
    VALUES (?, ?, ?, ?)
    """, (user_id, tool_id, action.upper(), quantity))

    conn.commit()
    conn.close()

    return redirect("/tools")


# ---------------- DELETE TOOL ----------------
@app.route("/delete_tool/<tool_id>")
def delete_tool(tool_id):

    if session.get("role") != "admin":
        return "Access Denied"

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM tools WHERE tool_id=?",
        (tool_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/tools")


# ---------------- ADD USER ----------------
@app.route("/add_user", methods=["GET", "POST"])
def add_user():

    if request.method == "POST":

        user_id = request.form["user_id"]
        name = request.form["name"]
        department = request.form["department"]
        priority = request.form["priority"]

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO users
        (user_id, name, department, priority_level)
        VALUES (?, ?, ?, ?)
        """, (user_id, name, department, priority))

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_user.html")


# ---------------- USERS PAGE ----------------
@app.route("/users")
def users():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    conn.close()

    return render_template("users.html", users=users)


# ---------------- BOOKINGS PAGE ----------------
@app.route("/bookings")
def bookings():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM bookings")
    bookings = cursor.fetchall()

    conn.close()

    return render_template("bookings.html", bookings=bookings)


# ---------------- USAGE LOGS ----------------
@app.route("/logs")
def logs():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM usage_logs")
    logs = cursor.fetchall()

    conn.close()

    return render_template("logs.html", logs=logs)

@app.route("/delete_machine/<machine_id>")
def delete_machine(machine_id):

    if session.get("role") != "admin":
        return "Access Denied"

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM machines WHERE machine_id=?",
        (machine_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/machines")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        user_id = request.form["user_id"]
        password = request.form["password"]

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
        "SELECT * FROM users WHERE user_id=? AND password=?",
        (user_id, password)
        )

        user = cursor.fetchone()

        if user:

            session["user"] = user["user_id"]
            session["role"] = user["role"]

            return redirect("/dashboard")

        else:
            return "Invalid login"

    return render_template("login.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/dashboard")


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)
