import os
import sys
import great_expectations as gx

# --------------------------------------------------
# 1. Snowflake credentials from environment variables
# --------------------------------------------------

snowflake_user = os.getenv("SNOWFLAKE_USER")
snowflake_password = os.getenv("SNOWFLAKE_PASSWORD")
snowflake_account = os.getenv("SNOWFLAKE_ACCOUNT")

# --------------------------------------------------
# 2. Create GX context
# --------------------------------------------------

context = gx.get_context()

# --------------------------------------------------
# 3. Connect to Snowflake
# --------------------------------------------------

connection_string = (
    f"snowflake://{snowflake_user}:{snowflake_password}"
    f"@{snowflake_account}/K12_DATA_PLATFORM/BRONZE"
    f"?warehouse=K12_WH&role=ACCOUNTADMIN"
)

datasource = context.data_sources.add_snowflake(
    name="k12_snowflake_campuses",
    connection_string=connection_string,
)

# --------------------------------------------------
# 4. Define BRONZE.CAMPUSES as a GX asset
# --------------------------------------------------

asset = datasource.add_table_asset(
    name="bronze_campuses",
    table_name="CAMPUSES",
)

batch_definition = asset.add_batch_definition_whole_table(
    name="campuses_whole_table"
)

batch = batch_definition.get_batch()

# --------------------------------------------------
# 5. Campus Data Quality Expectations
# --------------------------------------------------

expectations = [
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="CAMPUS_ID"
    ),

    gx.expectations.ExpectColumnValuesToBeUnique(
        column="CAMPUS_ID"
    ),

    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="CAMPUS_NAME"
    ),

    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="CITY"
    ),

    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="STATE"
    ),

    gx.expectations.ExpectTableRowCountToEqual(
        value=10
    ),
]

# --------------------------------------------------
# 6. Run validations
# --------------------------------------------------

print("\n--- CAMPUS DATA QUALITY RESULTS ---")

all_passed = True

for expectation in expectations:
    result = batch.validate(expectation)

    status = "PASS" if result.success else "FAIL"

    print(
        f"{expectation.__class__.__name__}: {status}"
    )

    if not result.success:
        all_passed = False

print("-----------------------------------")
print(f"Overall Campus Validation: {'PASS' if all_passed else 'FAIL'}")

if not all_passed:
    sys.exit(1)