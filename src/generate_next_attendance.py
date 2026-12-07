import csv
import os
import random
from datetime import datetime, timedelta

# -----------------------------
# Configuration
# -----------------------------

STUDENTS_FILE = "data/raw/students.csv"
OUTPUT_DIR = "data/raw/attendance"

RANDOM_SEED = 42

random.seed(RANDOM_SEED)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -----------------------------
# Read Students
# -----------------------------

student_ids = []

with open(STUDENTS_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        student_ids.append(row["STUDENT_ID"])

print(f"Loaded students: {len(student_ids)}")

# -----------------------------
# Find Latest Attendance Date
# -----------------------------

attendance_files = [
    file_name
    for file_name in os.listdir(OUTPUT_DIR)
    if file_name.startswith("attendance_")
    and file_name.endswith(".csv")
]

if not attendance_files:
    raise Exception("No existing attendance files found.")

attendance_dates = []

for file_name in attendance_files:

    date_string = (
        file_name
        .replace("attendance_", "")
        .replace(".csv", "")
    )

    attendance_date = datetime.strptime(
        date_string,
        "%Y-%m-%d"
    ).date()

    attendance_dates.append(attendance_date)

latest_date = max(attendance_dates)

print(f"Latest attendance date: {latest_date}")

# -----------------------------
# Calculate Next School Day
# -----------------------------

next_school_day = latest_date + timedelta(days=1)

# Monday = 0, Sunday = 6
while next_school_day.weekday() >= 5:
    next_school_day += timedelta(days=1)

print(f"Next school day: {next_school_day}")

# -----------------------------
# Generate Next Attendance Day
# -----------------------------

output_file = os.path.join(
    OUTPUT_DIR,
    f"attendance_{next_school_day}.csv"
)

if os.path.exists(output_file):
    raise Exception(
        f"Attendance file already exists: {output_file}"
    )

with open(output_file, "w", newline="") as file:

    writer = csv.writer(file)

    # Same header as generate_attendance.py
    writer.writerow([
        "STUDENT_ID",
        "ATTENDANCE_DATE",
        "ATTENDANCE_STATUS"
    ])

    for student_id in student_ids:

        attendance_status = random.choices(
            ["PRESENT", "ABSENT", "TARDY"],
            weights=[94, 4, 2],
            k=1
        )[0]

        writer.writerow([
            student_id,
            next_school_day,
            attendance_status
        ])

# -----------------------------
# Summary
# -----------------------------

print()
print("========================================")
print("NEXT ATTENDANCE DAY GENERATED")
print("========================================")
print(f"Attendance date: {next_school_day}")
print(f"Students: {len(student_ids)}")
print(f"Records created: {len(student_ids)}")
print(f"File created: {output_file}")
print("========================================")