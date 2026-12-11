import sys
from pathlib import Path
import great_expectations as gx

# --------------------------------------------------
# 1. Read Snowflake private key
# --------------------------------------------------

key_path = Path.home() / ".snowflake/adf_keys/adf_snowflake_key.p8"

private_key = "".join(
    line.strip()
    for line in key_path.read_text().splitlines()
    if not line.startswith("-----")
)

# --------------------------------------------------
# 2. Create GX context
# --------------------------------------------------

context = gx.get_context()

# --------------------------------------------------
# 3. Connect to Snowflake using Key Pair Authentication
# --------------------------------------------------

datasource = context.data_sources.add_snowflake(
    name="k12_snowflake_students",
    account="ZYVNUWA-WW19593",
    user="ADF_SERVICE_USER",
    database="K12_DATA_PLATFORM",
    schema="BRONZE",
    warehouse="K12_WH",
    role="ACCOUNTADMIN",
    private_key=private_key,
)

# --------------------------------------------------
# 4. Define BRONZE.STUDENTS as a GX asset
# --------------------------------------------------

asset = datasource.add_table_asset(
    name="bronze_students",
    table_name="STUDENTS",
)

batch_definition = asset.add_batch_definition_whole_table(
    name="students_whole_table"
)

batch = batch_definition.get_batch()

# --------------------------------------------------
# 5. Student Data Quality Expectations
# --------------------------------------------------

expectations = [

    # STUDENT_ID is required
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="STUDENT_ID"
    ),

    # Every student must have a unique ID
    gx.expectations.ExpectColumnValuesToBeUnique(
        column="STUDENT_ID"
    ),

    # Every student must belong to a campus
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="CAMPUS_ID"
    ),

    # Grade level is required
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="GRADE_LEVEL"
    ),

    # Enrollment date is required
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="ENROLLMENT_DATE"
    ),

    # Student status is required
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="STATUS"
    ),

    # Only valid student statuses are allowed
    gx.expectations.ExpectColumnValuesToBeInSet(
        column="STATUS",
        value_set=["ACTIVE", "WITHDRAWN"]
    ),

    # Expected synthetic student population
    gx.expectations.ExpectTableRowCountToEqual(
        value=10000
    ),
]

# --------------------------------------------------
# 6. Run validations
# --------------------------------------------------

print("\n--- STUDENT DATA QUALITY RESULTS ---")

all_passed = True

for expectation in expectations:
    result = batch.validate(expectation)

    status = "PASS" if result.success else "FAIL"

    print(
        f"{expectation.__class__.__name__}: {status}"
    )

    if not result.success:
        all_passed = False

print("------------------------------------")
print(f"Overall Student Validation: {'PASS' if all_passed else 'FAIL'}")

if not all_passed:
    sys.exit(1)