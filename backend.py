import sqlite3
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from contextlib import contextmanager


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

DB_PATH = Path(__file__).with_name("spacechill.db")
AREAS = [
    "Kantin Pacil",
    "Student Lounge 1",
    "Student Lounge 5",
]
REACTIONS = ["worth_it", "cold_ac", "skip"]

@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
# ==========================================
# 2. INITIALIZE DATABASE
# ==========================================
def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                area_name TEXT NOT NULL,
                occupancy INTEGER NOT NULL,
                tags TEXT,
                message TEXT,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS reactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                area_name TEXT NOT NULL,
                reaction_type TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()

# ==========================================
# 3. CROWDSOURCING: ADD REPORT
# ==========================================

def add_report(area_name, occupancy, tags=None, message=""):

    if area_name not in AREAS:
        raise ValueError("Area tidak ditemukan.")
    if not isinstance(occupancy, int) or not 0 <= occupancy <= 100:
        raise ValueError("Occupancy harus berupa angka 0-100.")
    if not isinstance(message, str) or len(message) > 120:
        raise ValueError("Pesan maksimal 120 karakter.")
    if tags is None:
        tags = []
    created_at = datetime.now(
        ZoneInfo("Asia/Jakarta")
    ).isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO reports
            (area_name, occupancy, tags, message, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            area_name,
            occupancy,
            json.dumps(tags),
            message.strip(),
            created_at
        ))
        conn.commit()

# ==========================================
# 4. GET RECENT REPORTS
# ==========================================
def get_recent_reports(area_name, limit=5):
    if area_name not in AREAS:
        raise ValueError("Area tidak ditemukan.")
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM reports
            WHERE area_name = ?
            ORDER BY id DESC
            LIMIT ?
        """, (area_name, limit)).fetchall()
    reports = []
    for row in rows:
        report = dict(row)
        report["tags"] = json.loads(report["tags"] or "[]")
        reports.append(report)
    return reports

# ==========================================
# 5. GET LATEST REPORT
# ==========================================

def get_latest_report(area_name):
    reports = get_recent_reports(area_name, limit=1)
    if not reports:
        return None
    
    return reports[0]

# ==========================================
# 6. CROWD REACTIONS
# ==========================================

def add_reaction(area_name, reaction_type):

    if area_name not in AREAS:
        raise ValueError("Area tidak ditemukan.")
    if reaction_type not in REACTIONS:
        raise ValueError("Jenis reaction tidak valid.")
    created_at = datetime.now(
        ZoneInfo("Asia/Jakarta")
    ).isoformat(timespec="seconds")
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO reactions
            (area_name, reaction_type, created_at)
            VALUES (?, ?, ?)
        """, (area_name, reaction_type, created_at))

        conn.commit()

# ==========================================
# 7. COUNT REACTIONS
# ==========================================

def get_reaction_counts(area_name):

    if area_name not in AREAS:
        raise ValueError("Area tidak ditemukan.")

    counts = {
        "worth_it": 0,
        "cold_ac": 0,
        "skip": 0
    }

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT reaction_type, COUNT(*) AS total
            FROM reactions
            WHERE area_name = ?
            GROUP BY reaction_type
        """, (area_name,)).fetchall()

    for row in rows:
        counts[row["reaction_type"]] = row["total"]

    return counts

# ==========================================
# 8. RUN DATABASE
# ==========================================

if __name__ == "__main__":
    init_db()
    print("SpaceChill database berhasil dibuat!")
