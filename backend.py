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
       
        conn.execute("""
            CREATE TABLE IF NOT EXISTS room_schedules (
                room_code TEXT PRIMARY KEY,
                building TEXT NOT NULL,
                floor TEXT NOT NULL,
                schedule TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS class_schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT NOT NULL,
                course_name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                day TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                room TEXT NOT NULL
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
# 8. IMPORT SLCM CLASS SCHEDULES
# ==========================================

def import_class_schedules(schedules):
    with get_connection() as conn:
        conn.execute("DELETE FROM class_schedules")

        for item in schedules:
            conn.execute("""
                INSERT INTO class_schedules (
                    course_code,
                    course_name,
                    class_name,
                    start_date,
                    end_date,
                    day,
                    start_time,
                    end_time,
                    room
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item["course_code"],
                item["course_name"],
                item["class_name"],
                item["start_date"],
                item["end_date"],
                item["day"],
                item["start_time"],
                item["end_time"],
                item["room"]
            ))

        conn.commit()

    return len(schedules)
    
def get_room_status(room_code):
    # with get_connection() as conn:
    #     data = conn.execute("""
    #         SELECT day, start_time, end_time, room, course_name
    #         FROM class_schedules
    #         WHERE room LIKE ?
    #     """, (f"{room_code}%",)).fetchall()

    # print("JADWAL RUANGAN:", [dict(row) for row in data])
    from datetime import datetime

    now = datetime.now(ZoneInfo("Asia/Jakarta"))

    hari_ini = [
        "Senin", "Selasa", "Rabu", "Kamis",
        "Jumat", "Sabtu", "Minggu"
    ][now.weekday()]

    tanggal_ini = now.date()
    waktu_sekarang = now.time()

    with get_connection() as conn:
        schedules = conn.execute("""
            SELECT *
            FROM class_schedules
            WHERE room LIKE ?
            AND day = ?
        """, (f"{room_code}%", hari_ini)).fetchall()

    for schedule in schedules:
        mulai = datetime.strptime(
            schedule["start_date"], "%d/%m/%Y"
        ).date()

        selesai = datetime.strptime(
            schedule["end_date"], "%d/%m/%Y"
        ).date()

        jam_mulai = datetime.strptime(
            schedule["start_time"], "%H:%M"
        ).time()

        jam_selesai = datetime.strptime(
            schedule["end_time"], "%H:%M"
        ).time()

        if (
            mulai <= tanggal_ini <= selesai
            and jam_mulai <= waktu_sekarang < jam_selesai
        ):
            return {
                "status": "Occupied",
                "course": schedule["course_name"],
                "class": schedule["class_name"],
                "end_time": schedule["end_time"]
            }

    return {
        "status": "Available",
        "course": None,
        "class": None,
        "end_time": None
    }

def get_room_daily_schedule(room_code):
    now = datetime.now(ZoneInfo("Asia/Jakarta"))

    hari_ini = [
        "Senin", "Selasa", "Rabu", "Kamis",
        "Jumat", "Sabtu", "Minggu"
    ][now.weekday()]

    tanggal_ini = now.date()

    with get_connection() as conn:
        schedules = conn.execute("""
            SELECT *
            FROM class_schedules
            WHERE room LIKE ?
            AND day = ?
            ORDER BY start_time ASC
        """, (f"{room_code}%", hari_ini)).fetchall()

    hasil = []

    for schedule in schedules:
        mulai = datetime.strptime(
            schedule["start_date"], "%d/%m/%Y"
        ).date()

        selesai = datetime.strptime(
            schedule["end_date"], "%d/%m/%Y"
        ).date()

        if mulai <= tanggal_ini <= selesai:
            hasil.append(dict(schedule))

    return hasil

def get_next_class(room_code):
    now = datetime.now(ZoneInfo("Asia/Jakarta"))
    schedules = get_room_daily_schedule(room_code)

    for schedule in schedules:
        jam_mulai = datetime.strptime(
            schedule["start_time"], "%H:%M"
        ).time()

        if jam_mulai > now.time():
            return {
                "course": schedule["course_name"],
                "start_time": schedule["start_time"]
            }

    return None


def get_all_rooms():
    with get_connection() as conn:
        rooms = conn.execute("""
            SELECT DISTINCT room
            FROM class_schedules
            WHERE room IS NOT NULL
            ORDER BY room ASC
        """).fetchall()

    return [row["room"] for row in rooms]

def get_room_code(room_name):
    if room_name.startswith("Lab"):
        return room_name.split(" --- ")[0].strip()

    return room_name.split(" (")[0].strip()


# ==========================================
# 9. RUN DATABASE
# ==========================================

if __name__ == "__main__":
    init_db()
    print("SpaceChill database berhasil dibuat!")
