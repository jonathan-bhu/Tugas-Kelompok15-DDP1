import backend
import re
from pathlib import Path


FILE_JADWAL = Path(__file__).with_name("jadwal_slcm.txt")

HARI = [
    "Senin", "Selasa", "Rabu", "Kamis",
    "Jumat", "Sabtu", "Minggu"
]


def parse_slcm_text(text):
    schedules = []

    current_course = {}
    current_class = None

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        # 1. Membaca informasi mata kuliah
        course_match = re.match(
            r"^([A-Z]{4}\d{6})\s*-\s*(.+?)\s*\(\d+\s*SKS,",
            line
        )

        if course_match:
            current_course = {
                "course_code": course_match.group(1),
                "course_name": course_match.group(2).strip()
            }
            continue

        # 2. Membaca nama kelas
        class_match = re.match(r"^\d+\s+Kelas:\s*(.+)", line)

        if class_match:
            current_class = {
                **current_course,
                "class_name": class_match.group(1).split("\t")[0].strip(),
                "start_date": None,
                "end_date": None
            }
            continue

        if current_class is None:
            continue

        # 3. Membaca periode perkuliahan
        date_match = re.match(
            r"^(\d{2}/\d{2}/\d{4})\s*-\s*(\d{2}/\d{2}/\d{4})$",
            line
        )

        if date_match and current_class["start_date"] is None:
            current_class["start_date"] = date_match.group(1)
            current_class["end_date"] = date_match.group(2)
            continue

        # 4. Membaca jadwal hari dan jam
        schedule_match = re.match(
            r"^(Senin|Selasa|Rabu|Kamis|Jumat|Sabtu|Minggu),\s*"
            r"(\d{1,2}[.:]\d{2})\s*-\s*"
            r"(\d{1,2}[.:]\d{2})\s*\((.+)\)$",
            line
        )

        if schedule_match:
            start_time = schedule_match.group(2).replace(".", ":")
            end_time = schedule_match.group(3).replace(".", ":")

            schedules.append({
                **current_class,
                "day": schedule_match.group(1),
                "start_time": start_time,
                "end_time": end_time,
                "room": schedule_match.group(4).strip()
            })

    return schedules


def main():
    text = FILE_JADWAL.read_text(encoding="utf-8")
    schedules = parse_slcm_text(text)

    backend.init_db()
    total = backend.import_class_schedules(schedules)

    print(f"Total sesi berhasil dibaca: {len(schedules)}")
    print(f"Total sesi berhasil masuk database: {total}")

    print("\nContoh hasil parsing:")
    for schedule in schedules[:5]:
        print(schedule)


if __name__ == "__main__":
    main()
