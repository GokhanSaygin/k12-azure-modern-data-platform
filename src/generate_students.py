import csv
import os
import random
from datetime import date, timedelta

# -----------------------------
# Configuration
# -----------------------------

OUTPUT_DIR = "data/raw"
NUM_STUDENTS = 10000
RANDOM_SEED = 42

random.seed(RANDOM_SEED)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -----------------------------
# Campus IDs
# -----------------------------

campus_ids = [
    "CAMP001",
    "CAMP002",
    "CAMP003",
    "CAMP004",
    "CAMP005",
    "CAMP006",
    "CAMP007",
    "CAMP008",
    "CAMP009",
    "CAMP010",
]

# -----------------------------
# Generate Students
# -----------------------------

students = [
    [
        "STUDENT_ID",
        "CAMPUS_ID",
        "GRADE_LEVEL",
        "ENROLLMENT_DATE",
        "STATUS",
    ]
]

school_year_start = date(2026, 8, 10)

for i in range(1, NUM_STUDENTS + 1):

    student_id = f"STU{i:06d}"

    campus_id = random.choice(campus_ids)

    grade_level = random.randint(0, 12)

    enrollment_offset = random.randint(0, 730)
    enrollment_date = school_year_start - timedelta(days=enrollment_offset)

    status = random.choices(
        ["ACTIVE", "WITHDRAWN"],
        weights=[95, 5],
        k=1,
    )[0]

    students.append(
        [
            student_id,
            campus_id,
            grade_level,
            enrollment_date,
            status,
        ]
    )

# -----------------------------
# Write CSV
# -----------------------------

output_file = os.path.join(OUTPUT_DIR, "students.csv")

with open(output_file, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerows(students)

print(f"Created {output_file}")
print(f"Total students: {len(students) - 1}")