# 🎓 K-12 Modern Data Engineering Platform

An end-to-end K-12 data engineering project designed to simulate a modern school district data platform using **Azure, Snowflake, dbt, Great Expectations, Dagster, OpenTofu, and Microsoft Fabric**.

The platform processes synthetic student, campus, and attendance data through a production-style pipeline, from raw data generation and cloud ingestion to data quality validation, transformation, orchestration, analytics, and stakeholder-facing dashboards.

> [!NOTE]
> This project uses entirely **synthetic data** and was built for educational and portfolio purposes. It does not contain private student data or proprietary IDEA Public Schools data.

---

## 📌 Project Overview

The project simulates a K-12 attendance data platform supporting analytics such as:

- Daily attendance monitoring
- Campus-level attendance performance
- Grade-level attendance trends
- Chronic absenteeism
- Student attendance risk identification

### 📊 Dataset Scale

| Dataset | Records |
|---|---:|
| Campuses | 10 |
| Students | 10,000 |
| Attendance Records | 300,000 |
| Processed Attendance Files | 30 |

The final validated baseline contains **10 campuses, 10,000 students, 300,000 attendance records, and 30 processed attendance files**.

---

## 🏗️ Architecture

```text
Synthetic K-12 Data
        |
        v
Azure Blob Storage
        |
        v
Azure Data Factory
        |
        v
Snowflake BRONZE
        |
        +----> Great Expectations
        |      Data Quality Validation
        |
        v
dbt SILVER
Cleaning • Standardization • Deduplication
        |
        v
dbt GOLD
Attendance KPIs • Student Risk • Chronic Absenteeism
        |
        v
Microsoft Fabric
Analytics Model • Stakeholder Dashboards


Supporting Engineering Components

Dagster     -> Pipeline orchestration and failure isolation
OpenTofu    -> Infrastructure as Code and Azure resource management
Data Diff   -> Data change / downstream impact analysis
GitHub      -> Version control and project recovery
```

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| 🐍 Data Generation | Python |
| ☁️ Raw Storage | Azure Blob Storage |
| 🔄 Data Ingestion | Azure Data Factory |
| ❄️ Cloud Data Warehouse | Snowflake |
| 🧪 Data Quality | Great Expectations |
| 🔧 Transformation & Testing | dbt |
| 🎯 Orchestration | Dagster |
| 🔍 Data Change Analysis | Datafold-style data diff checks |
| 🏗️ Infrastructure as Code | OpenTofu |
| 📊 Analytics & Visualization | Microsoft Fabric |
| 🗂️ Version Control | Git & GitHub |

---

# 🧪 Phase 1 — Synthetic Data Generation & Pre-Ingestion Validation

Synthetic K-12 datasets are generated with **Python** to create a reproducible environment for testing the complete data pipeline.

The generated datasets include:

- **Campuses** — campus identifiers, names, and states
- **Students** — student IDs, campus assignments, grade levels, enrollment dates, and enrollment status
- **Attendance** — daily student attendance records with `PRESENT`, `ABSENT`, and `TARDY` statuses

A fixed random seed is used so the dataset can be reproduced consistently during development and testing.

### 🛡️ Pre-Ingestion Data Quality Gate

Before any data is loaded into the cloud data platform, Python validation checks are executed against the generated files.

#### Students

- Missing `STUDENT_ID`
- Duplicate `STUDENT_ID`

#### Attendance

- Missing `STUDENT_ID`
- Invalid attendance statuses
- Unknown student IDs
- Duplicate student/date attendance records

This validation layer intentionally catches data quality problems **before ingestion**, preventing known bad data from unnecessarily entering downstream systems.

> [!IMPORTANT]
> **Engineering Highlight — Shift-Left Data Quality**
>
> Data quality begins before the warehouse. Pre-ingestion validation provides an early quality gate, while additional validation and business-rule testing continue later in the pipeline.

# ☁️ Phase 2 — Azure Storage & Data Ingestion

Validated datasets are stored in **Azure Blob Storage** and ingested into the **Snowflake Bronze layer** using **Azure Data Factory (ADF)**.

### 🔄 Ingestion Strategy

| Dataset | Strategy |
|---|---|
| Campuses | Full refresh |
| Students | Full refresh |
| Attendance | Incremental |

Attendance is processed incrementally, while `ATTENDANCE_PROCESSED_FILES` tracks previously loaded files to prevent duplicate ingestion.

> [!IMPORTANT]
> **Engineering Highlight — Idempotent Pipelines**
>
> The pipeline is designed to be safely rerun without repeatedly loading the same attendance files.

During development, ADF integration constraints around file handling and CSV configuration led to a more controlled **staging-based ingestion design**, making failures easier to isolate and recover from.

# ❄️ Phase 3 — Snowflake Bronze Layer

Data ingested by ADF lands in the **Snowflake Bronze layer**, preserving source-level data before downstream transformations.

Bronze contains the core datasets:

- `CAMPUSES`
- `STUDENTS`
- `ATTENDANCE`
- `ATTENDANCE_PROCESSED_FILES`

### 🔎 Auditability & Lineage

Each ingested record retains metadata such as `SOURCE_FILE` and `LOADED_AT`.

> [!IMPORTANT]
> **Engineering Highlight — Traceability**
>
> `SOURCE_FILE` and `LOADED_AT` allow problematic records to be traced back to their original source file, supporting troubleshooting and targeted reprocessing.

# 🧪 Phase 4 — Great Expectations Data Quality

**Great Expectations (GX)** validates Bronze data before downstream transformations.

Checks cover required fields, accepted values, uniqueness, and referential integrity between students, campuses, and attendance.

> [!IMPORTANT]
> **Engineering Highlight — Layered Data Quality**
>
> **Great Expectations → Is incoming Bronze data valid and quality-controlled?**

---

# 🔄 Phase 5 — dbt Silver Transformations

**dbt** transforms Bronze data into standardized and trusted **Silver models**.

Silver applies cleaning, normalization, referential checks, and attendance deduplication.

```sql
ROW_NUMBER() OVER (
    PARTITION BY STUDENT_ID, ATTENDANCE_DATE
    ORDER BY LOADED_AT DESC
)
```

> [!IMPORTANT]
> **Engineering Highlight — Deterministic Deduplication**
>
> One attendance record is retained per **student + date**, with the latest loaded record taking precedence.

---

# 🥇 Phase 6 — dbt Gold Analytics

The **Gold layer** converts trusted Silver data into analytics-ready models:

- `STUDENT_ATTENDANCE_RISK`
- `CAMPUS_DAILY_ATTENDANCE`
- `GRADE_ATTENDANCE_SUMMARY`
- `CAMPUS_CHRONIC_ABSENTEEISM`

dbt manages model dependencies and automated data tests across the transformation layer.

> [!IMPORTANT]
> **Engineering Highlight — Dependency-Aware Transformation**
>
> dbt builds and tests models in dependency order, keeping business logic modular, testable, and reproducible.

---

# 🎯 Phase 7 — Dagster Orchestration

**Dagster** coordinates data-quality validation and dbt transformation workflows.

Pipeline stages can be monitored independently, making it easier to identify whether a failure occurred during validation or transformation.

> [!IMPORTANT]
> **Engineering Highlight — Failure Isolation**
>
> A successful GX validation followed by a dbt failure immediately narrows troubleshooting to the transformation layer.

---

# 🔍 Phase 8 — Data Change & Impact Analysis

Data change analysis was implemented using **custom data-diff checks** aligned with Datafold principles.

Before-and-after datasets can be compared to understand how model or logic changes affect downstream results.

> [!NOTE]
> **Tool Roles**
>
> **Great Expectations** → Is incoming Bronze data valid?  
> **dbt tests** → Are transformed models and business rules correct?  
> **Data Diff** → How do data/model changes affect downstream data?

---

# 🏗️ Phase 9 — Infrastructure as Code with OpenTofu

**OpenTofu** is used to bring existing Azure infrastructure under Infrastructure as Code management.

Existing resources were **imported into state rather than recreated**, including the Resource Group, Storage Account, Blob Container, and Azure Data Factory.

> [!IMPORTANT]
> **Engineering Highlight — Safe IaC Adoption**
>
> After importing existing infrastructure, `tofu plan` was reviewed for drift before making changes instead of blindly applying infrastructure configuration.

---

# 📊 Phase 10 — Microsoft Fabric Analytics

Gold-layer datasets are presented through **Microsoft Fabric** dashboards for stakeholder-facing attendance analytics.

The reporting layer includes:

- Executive Overview
- Campus Analysis
- Attendance Rate by Grade Level
- Student Risk Analysis

### Executive Overview

![Executive Overview](fabric/screenshots/executive-overview.png)

### Campus Analysis

![Campus Analysis](fabric/screenshots/campus-analysis.png)

### Attendance Rate by Grade Level

![Attendance Rate by Grade Level](fabric/screenshots/grade-attendance.png)

### Student Risk Analysis

![Student Risk Analysis](fabric/screenshots/student-risk-analysis.png)

> [!IMPORTANT]
> **Engineering Highlight — From Data to Decisions**
>
> The platform does not stop at data transformation. Gold models are converted into stakeholder-facing analytics that help identify attendance trends, campus performance, and students who may require intervention.

---

## 📈 Final Validated Baseline

| Metric | Result |
|---|---:|
| Campuses | 10 |
| Students | 10,000 |
| Attendance Records | 300,000 |
| Processed Attendance Files | 30 |
| Overall Attendance Rate | **93.96%** |
| Chronic Absenteeism Rate | **10.21%** |
| Chronically Absent Students | **1,021** |

---

## 💡 Key Engineering Takeaways

This project demonstrates practical experience with:

- End-to-end cloud data pipeline design
- Incremental and idempotent ingestion
- Bronze / Silver / Gold architecture
- Data quality at multiple pipeline stages
- SQL transformation and deduplication
- Dependency-aware dbt modeling
- Pipeline orchestration and failure isolation
- Data lineage and auditability
- Data change / impact analysis
- Infrastructure as Code
- Business-facing analytics with Microsoft Fabric

> **Great Expectations validates incoming data. dbt validates transformed models. Data-diff analysis evaluates the impact of change.**

---

## 📁 Repository Structure

```text
├── adf/                    # Azure Data Factory assets
├── dagster/                # Pipeline orchestration
├── datafold/               # Data-diff / impact analysis
├── dbt/                    # Silver & Gold transformations
├── fabric/                 # Microsoft Fabric assets & screenshots
├── great_expectations/     # Bronze data-quality validation
├── opentofu/               # Infrastructure as Code
├── src/                    # Data generation & pre-ingestion validation
└── docs/                   # Snowflake DDL & recovery documentation
```

---

## 🎯 Project Purpose

This project was built to demonstrate how modern data engineering practices can be applied to a realistic **K-12 education analytics use case**.

All student, campus, and attendance data is **synthetically generated**. No private student information or proprietary school-system data is used.