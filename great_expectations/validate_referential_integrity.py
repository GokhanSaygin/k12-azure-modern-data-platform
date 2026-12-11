import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from cryptography.hazmat.primitives import serialization

# --------------------------------------------------
# 1. Read Snowflake private key
# --------------------------------------------------

key_path = Path.home() / ".snowflake/adf_keys/adf_snowflake_key.p8"

with open(key_path, "rb") as key_file:
    private_key = serialization.load_pem_private_key(
        key_file.read(),
        password=None,
    )

private_key_bytes = private_key.private_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)

# --------------------------------------------------
# 2. Snowflake connection using Key Pair Authentication
# --------------------------------------------------

connection_string = (
    "snowflake://ADF_SERVICE_USER"
    "@ZYVNUWA-WW19593/K12_DATA_PLATFORM/BRONZE"
    "?warehouse=K12_WH&role=ACCOUNTADMIN"
)

engine = create_engine(
    connection_string,
    connect_args={
        "authenticator": "SNOWFLAKE_JWT",
        "private_key": private_key_bytes,
    },
)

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