import sqlite3

# Connect to database (creates file if not exists)
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# ---------------- USERS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    priority_level INTEGER DEFAULT 1,
    role TEXT DEFAULT 'user'
)
""")

# ---------------- TOOLS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tool_id TEXT UNIQUE NOT NULL,
    tool_name TEXT NOT NULL,
    category TEXT,
    quantity INTEGER NOT NULL,
    maintenance_status TEXT DEFAULT 'Available'
)
""")

# ---------------- BOOKINGS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    tool_id TEXT NOT NULL,
    date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    status TEXT DEFAULT 'Pending',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# ---------------- USAGE LOGS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS usage_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT,
    tool_id TEXT,
    action TEXT,
    quantity INTEGER,
    log_time DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# ---------------- INDEX FOR PERFORMANCE ----------------
cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_tool_date
ON bookings(tool_id, date)
""")

# ---------------- MACHINES TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS machines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id TEXT UNIQUE NOT NULL,
    machine_name TEXT NOT NULL,
    purchase_date TEXT,
    location TEXT,
    last_maintenance TEXT,
    person_id TEXT,
    status TEXT DEFAULT 'Working'
)
""")

# ---------------- MACHINE LOGS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS machine_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id TEXT,
    issue_type TEXT,
    description TEXT,
    solution TEXT,
    log_time DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("All tables created successfully!")
