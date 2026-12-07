import os
import sys
from sqlalchemy import create_engine, text

# --------------------------------------------------
# 1. Snowflake credentials from environment variables
# --------------------------------------------------

snowflake_user = os.getenv("SNOWFLAKE_USER")
snowflake_password = os.getenv("SNOWFLAKE_PASSWORD")
snowflake_account = os.getenv("SNOWFLAKE_ACCOUNT")

# --------------------------------------------------
# 2. Snowflake connection
# --------------------------------------------------

connection_string = (
    f"snowflake://{snowflake_user}:{snowflake_password}"
    f"@{snowflake_account}/K12_DATA_PLATFORM/BRONZE"
    f"?warehouse=K12_WH&role=ACCOUNTADMIN"
)

engine = create_engine(connection_string)

# --------------------------------------------------
# 3. Referential Integrity Queries
# --------------------------------------------------

student_campus_query = text("""
    SELECT COUNT(*) AS INVALID_CAMPUS_REFERENCES
    FROM STUDENTS s
    LEFT JOIN CAMPUSES c
        ON s.CAMPUS_ID = c.CAMPUS_ID
    WHERE c.CAMPUS_ID IS NULL
""")

attendance_student_query = text("""
    SELECT COUNT(*) AS INVALID_STUDENT_REFERENCES
    FROM ATTENDANCE a
    LEFT JOIN STUDENTS s
        ON a.STUDENT_ID = s.STUDENT_ID
    WHERE s.STUDENT_ID IS NULL
""")

# --------------------------------------------------
# 4. Run validations
# --------------------------------------------------

print("\n--- REFERENTIAL INTEGRITY RESULTS ---")

with engine.connect() as connection:

    invalid_campuses = connection.execute(
        student_campus_query
    ).scalar()

    invalid_students = connection.execute(
        attendance_student_query
    ).scalar()

# Students -> Campuses
campus_status = "PASS" if invalid_campuses == 0 else "FAIL"

print(
    f"STUDENTS.CAMPUS_ID -> CAMPUSES.CAMPUS_ID: "
    f"{campus_status} "
    f"(invalid references: {invalid_campuses})"
)

# Attendance -> Students
student_status = "PASS" if invalid_students == 0 else "FAIL"

print(
    f"ATTENDANCE.STUDENT_ID -> STUDENTS.STUDENT_ID: "
    f"{student_status} "
    f"(invalid references: {invalid_students})"
)

# Overall result
all_passed = (
    invalid_campuses == 0
    and invalid_students == 0
)

print("-----------------------------------------")
print(
    f"Overall Referential Integrity: "
    f"{'PASS' if all_passed else 'FAIL'}"
)

engine.dispose()

if not all_passed:
    sys.exit(1)