from pathlib import Path
import great_expectations as gx

# Read existing private key
key_path = Path.home() / ".snowflake/adf_keys/adf_snowflake_key.p8"

private_key = "".join(
    line.strip()
    for line in key_path.read_text().splitlines()
    if not line.startswith("-----")
)

# Create GX context
context = gx.get_context()

# Snowflake connection using Key Pair
datasource = context.data_sources.add_snowflake(
    name="k12_snowflake",
    account="ZYVNUWA-WW19593",
    user="ADF_SERVICE_USER",
    database="K12_DATA_PLATFORM",
    schema="BRONZE",
    warehouse="K12_WH",
    role="ACCOUNTADMIN",
    private_key=private_key,
)

print("Great Expectations connected to Snowflake successfully!")