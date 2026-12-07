import csv
import glob
import os

# -----------------------------
# Configuration
# -----------------------------

CAMPUSES_FILE = "data/raw/campuses.csv"
STUDENTS_FILE = "data/raw/students.csv"
ATTENDANCE_DIR = "data/raw/attendance"

VALID_STUDENT_STATUSES = {"ACTIVE", "WITHDRAWN"}
VALID_ATTENDANCE_STATUSES = {"PRESENT", "ABSENT", "TARDY"}

EXPECTED_CAMPUSES = 10
EXPECTED_STUDENTS = 10000
EXPECTED_ATTENDANCE_FILES = 30
EXPECTED_ATTENDANCE_RECORDS = 300000

errors = []

# -----------------------------
# Validate Campuses
# -----------------------------

campus_ids = set()
campus_row_count = 0

with open(CAMPUSES_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        campus_row_count += 1
        campus_id = row["CAMPUS_ID"].strip()

        if not campus_id:
            errors.append("Campus record has a missing CAMPUS_ID.")

        if campus_id in campus_ids:
            errors.append(f"Duplicate CAMPUS_ID found: {campus_id}")

        campus_ids.add(campus_id)

if campus_row_count != EXPECTED_CAMPUSES:
    errors.append(
        f"Expected {EXPECTED_CAMPUSES} campuses, found {campus_row_count}."
    )

print(f"Campuses checked: {campus_row_count}")

# -----------------------------
# Validate Students
# -----------------------------

student_ids = set()
student_row_count = 0

with open(STUDENTS_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        student_row_count += 1

        student_id = row["STUDENT_ID"].strip()
        campus_id = row["CAMPUS_ID"].strip()
        status = row["STATUS"].strip()

        if not student_id:
            errors.append("Student record has a missing STUDENT_ID.")

        if student_id in student_ids:
            errors.append(f"Duplicate STUDENT_ID found: {student_id}")

        student_ids.add(student_id)

        if campus_id not in campus_ids:
            errors.append(
                f"Unknown CAMPUS_ID {campus_id} for student {student_id}"
            )

        if status not in VALID_STUDENT_STATUSES:
            errors.append(
                f"Invalid student status '{status}' for {student_id}"
            )

if student_row_count != EXPECTED_STUDENTS:
    errors.append(
        f"Expected {EXPECTED_STUDENTS} students, found {student_row_count}."
    )

print(f"Students checked: {student_row_count}")

# -----------------------------
# Validate Attendance
# -----------------------------

attendance_files = sorted(
    glob.glob(os.path.join(ATTENDANCE_DIR, "*.csv"))
)

attendance_row_count = 0
attendance_keys = set()

if len(attendance_files) != EXPECTED_ATTENDANCE_FILES:
    errors.append(
        f"Expected {EXPECTED_ATTENDANCE_FILES} attendance files, "
        f"found {len(attendance_files)}."
    )

for attendance_file in attendance_files:

    with open(attendance_file, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            attendance_row_count += 1

            student_id = row["STUDENT_ID"].strip()
            attendance_date = row["ATTENDANCE_DATE"].strip()
            attendance_status = row["ATTENDANCE_STATUS"].strip()

            # Referential integrity check
            if student_id not in student_ids:
                errors.append(
                    f"Unknown STUDENT_ID in attendance: {student_id}"
                )

            # Valid attendance status check
            if attendance_status not in VALID_ATTENDANCE_STATUSES:
                errors.append(
                    f"Invalid attendance status "
                    f"'{attendance_status}' for {student_id}"
                )

            # Duplicate student/date check
            attendance_key = (student_id, attendance_date)

            if attendance_key in attendance_keys:
                errors.append(
                    f"Duplicate attendance record: "
                    f"{student_id} on {attendance_date}"
                )

            attendance_keys.add(attendance_key)

if attendance_row_count != EXPECTED_ATTENDANCE_RECORDS:
    errors.append(
        f"Expected {EXPECTED_ATTENDANCE_RECORDS} attendance records, "
        f"found {attendance_row_count}."
    )

print(f"Attendance files checked: {len(attendance_files)}")
print(f"Attendance records checked: {attendance_row_count}")

# -----------------------------
# Final Result
# -----------------------------

print("\n-----------------------------")
print("DATA VALIDATION RESULT")
print("-----------------------------")

if errors:
    print("FAILED ❌")
    print(f"Total errors: {len(errors)}")

    for error in errors[:20]:
        print(f"- {error}")

    if len(errors) > 20:
        print(f"... and {len(errors) - 20} more errors.")

    raise SystemExit(1)

else:
    print("PASSED ✅")
    print("All source data quality checks passed.")