import os
import great_expectations as gx

# Read Snowflake credentials from environment variables
snowflake_user = os.getenv("SNOWFLAKE_USER")
snowflake_password = os.getenv("SNOWFLAKE_PASSWORD")
snowflake_account = os.getenv("SNOWFLAKE_ACCOUNT")

# Create GX context
context = gx.get_context()

# Snowflake connection string
connection_string = (
    f"snowflake://{snowflake_user}:{snowflake_password}"
    f"@{snowflake_account}/K12_DATA_PLATFORM/BRONZE"
    f"?warehouse=K12_WH&role=ACCOUNTADMIN"
)

# Add Snowflake datasource
datasource = context.data_sources.add_snowflake(
    name="k12_snowflake",
    connection_string=connection_string,
)

print("✅ Great Expectations connected to Snowflake successfully!")