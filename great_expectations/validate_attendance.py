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
    name="k12_snowflake_attendance",
    account="ZYVNUWA-WW19593",
    user="ADF_SERVICE_USER",
    database="K12_DATA_PLATFORM",
    schema="BRONZE",
    warehouse="K12_WH",
    role="ACCOUNTADMIN",
    private_key=private_key,
)

# --------------------------------------------------
# 4. Define BRONZE.ATTENDANCE as a GX asset
# --------------------------------------------------

asset = datasource.add_table_asset(
    name="bronze_attendance",
    table_name="ATTENDANCE",
)

batch_definition = asset.add_batch_definition_whole_table(
    name="attendance_whole_table"
)

batch = batch_definition.get_batch()

# --------------------------------------------------
# 5. Attendance Data Quality Expectations
# --------------------------------------------------

expectations = [

    # Student ID is required
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="STUDENT_ID"
    ),

    # Attendance date is required
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="ATTENDANCE_DATE"
    ),

    # Attendance status is required
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="ATTENDANCE_STATUS"
    ),

    # Only valid attendance statuses are allowed
    gx.expectations.ExpectColumnValuesToBeInSet(
        column="ATTENDANCE_STATUS",
        value_set=["PRESENT", "ABSENT", "TARDY"]
    ),

    # Student + attendance date must be unique
    gx.expectations.ExpectCompoundColumnsToBeUnique(
        column_list=["STUDENT_ID", "ATTENDANCE_DATE"]
    ),

    # Expected attendance volume
    gx.expectations.ExpectTableRowCountToBeBetween(
        min_value=290000,
        max_value=310000
    ),
]

# --------------------------------------------------
# 6. Run validations
# --------------------------------------------------

print("\n--- ATTENDANCE DATA QUALITY RESULTS ---")

all_passed = True

for expectation in expectations:
    result = batch.validate(expectation)

    status = "PASS" if result.success else "FAIL"

    print(
        f"{expectation.__class__.__name__}: {status}"
    )

    if not result.success:
        all_passed = False

print("---------------------------------------")

print(
    f"Overall Attendance Validation: "
    f"{'PASS' if all_passed else 'FAIL'}"
)

if not all_passed:
    sys.exit(1)