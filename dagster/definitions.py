import json
import subprocess
import time

import dagster as dg


# ============================================================
# ADF - CAMPUSES INGESTION
# ============================================================

@dg.asset
def adf_ingest_campuses():
    trigger_result = subprocess.run(
        [
            "az", "datafactory", "pipeline", "create-run",
            "--factory-name", "adf-k12-data-platform",
            "--resource-group", "rg-k12-data-platform",
            "--name", "pl_ingest_campuses"
        ],
        capture_output=True,
        text=True
    )

    if trigger_result.returncode != 0:
        raise Exception(
            f"Failed to trigger ADF campuses pipeline: {trigger_result.stderr}"
        )

    run_id = json.loads(trigger_result.stdout)["runId"]

    while True:
        status_result = subprocess.run(
            [
                "az", "datafactory", "pipeline-run", "show",
                "--factory-name", "adf-k12-data-platform",
                "--resource-group", "rg-k12-data-platform",
                "--run-id", run_id
            ],
            capture_output=True,
            text=True
        )

        if status_result.returncode != 0:
            raise Exception(
                f"Failed to check ADF campuses status: {status_result.stderr}"
            )

        status = json.loads(status_result.stdout)["status"]

        if status == "Succeeded":
            return "ADF campuses ingestion completed successfully!"

        if status in ["Failed", "Cancelled"]:
            raise Exception(
                f"ADF campuses ingestion failed with status: {status}"
            )

        time.sleep(10)


# ============================================================
# ADF - STUDENTS INGESTION
# ============================================================

@dg.asset
def adf_ingest_students():
    trigger_result = subprocess.run(
        [
            "az", "datafactory", "pipeline", "create-run",
            "--factory-name", "adf-k12-data-platform",
            "--resource-group", "rg-k12-data-platform",
            "--name", "pl_ingest_students"
        ],
        capture_output=True,
        text=True
    )

    if trigger_result.returncode != 0:
        raise Exception(
            f"Failed to trigger ADF students pipeline: {trigger_result.stderr}"
        )

    run_id = json.loads(trigger_result.stdout)["runId"]

    while True:
        status_result = subprocess.run(
            [
                "az", "datafactory", "pipeline-run", "show",
                "--factory-name", "adf-k12-data-platform",
                "--resource-group", "rg-k12-data-platform",
                "--run-id", run_id
            ],
            capture_output=True,
            text=True
        )

        if status_result.returncode != 0:
            raise Exception(
                f"Failed to check ADF students status: {status_result.stderr}"
            )

        status = json.loads(status_result.stdout)["status"]

        if status == "Succeeded":
            return "ADF students ingestion completed successfully!"

        if status in ["Failed", "Cancelled"]:
            raise Exception(
                f"ADF students ingestion failed with status: {status}"
            )

        time.sleep(10)


# ============================================================
# ADF - ATTENDANCE INGESTION
# ============================================================

@dg.asset
def adf_ingest_attendance():
    trigger_result = subprocess.run(
        [
            "az", "datafactory", "pipeline", "create-run",
            "--factory-name", "adf-k12-data-platform",
            "--resource-group", "rg-k12-data-platform",
            "--name", "pl_ingest_attendance"
        ],
        capture_output=True,
        text=True
    )

    if trigger_result.returncode != 0:
        raise Exception(
            f"Failed to trigger ADF attendance pipeline: {trigger_result.stderr}"
        )

    run_id = json.loads(trigger_result.stdout)["runId"]

    while True:
        status_result = subprocess.run(
            [
                "az", "datafactory", "pipeline-run", "show",
                "--factory-name", "adf-k12-data-platform",
                "--resource-group", "rg-k12-data-platform",
                "--run-id", run_id
            ],
            capture_output=True,
            text=True
        )

        if status_result.returncode != 0:
            raise Exception(
                f"Failed to check ADF attendance status: {status_result.stderr}"
            )

        status = json.loads(status_result.stdout)["status"]

        if status == "Succeeded":
            return "ADF attendance ingestion completed successfully!"

        if status in ["Failed", "Cancelled"]:
            raise Exception(
                f"ADF attendance ingestion failed with status: {status}"
            )

        time.sleep(10)


# ============================================================
# GREAT EXPECTATIONS QUALITY GATE
# Runs only after ALL ADF ingestion assets succeed
# ============================================================

@dg.asset(
    deps=[
        adf_ingest_campuses,
        adf_ingest_students,
        adf_ingest_attendance
    ]
)
def great_expectations_quality_gate():
    result = subprocess.run(
        ["python", "great_expectations/run_all_validations.py"],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        raise Exception("Great Expectations quality gate failed")

    return "Great Expectations validation passed!"


# ============================================================
# DBT BUILD
# Runs only after Great Expectations passes
# ============================================================

@dg.asset(deps=[great_expectations_quality_gate])
def dbt_build():
    result = subprocess.run(
        ["dbt", "build"],
        cwd="dbt/k12_data_platform",
        capture_output=True,
        text=True
    )

    print("=== DBT STDOUT ===")
    print(result.stdout)

    print("=== DBT STDERR ===")
    print(result.stderr)

    if result.returncode != 0:
        raise Exception(
            f"dbt build failed with exit code {result.returncode}"
        )

    return "dbt build completed successfully!"


# ============================================================
# DAGSTER DEFINITIONS
# ============================================================

defs = dg.Definitions(
    assets=[
        adf_ingest_campuses,
        adf_ingest_students,
        adf_ingest_attendance,
        great_expectations_quality_gate,
        dbt_build
    ]
)