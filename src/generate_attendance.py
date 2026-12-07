import csv
import os
import random
from datetime import date, timedelta

# -----------------------------
# Configuration
# -----------------------------

STUDENTS_FILE = "data/raw/students.csv"
OUTPUT_DIR = "data/raw/attendance"

NUM_SCHOOL_DAYS = 30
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
# Generate School Days
# -----------------------------

school_days = []

current_date = date(2026, 8, 10)

while len(school_days) < NUM_SCHOOL_DAYS:

    # Monday = 0, Sunday = 6
    if current_date.weekday() < 5:
        school_days.append(current_date)

    current_date += timedelta(days=1)

print(f"School days generated: {len(school_days)}")

# -----------------------------
# Generate Attendance
# -----------------------------

total_records = 0

for school_day in school_days:

    output_file = os.path.join(
        OUTPUT_DIR,
        f"attendance_{school_day}.csv"
    )

    with open(output_file, "w", newline="") as file:

        writer = csv.writer(file)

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
                school_day,
                attendance_status
            ])

            total_records += 1

# -----------------------------
# Summary
# -----------------------------

print(f"Attendance files created: {len(school_days)}")
print(f"Total attendance records: {total_records}")