create or replace database K12_DATA_PLATFORM;

create or replace schema K12_DATA_PLATFORM.BRONZE;

create or replace TABLE K12_DATA_PLATFORM.BRONZE.ATTENDANCE (
	STUDENT_ID VARCHAR(16777216),
	ATTENDANCE_DATE DATE,
	ATTENDANCE_STATUS VARCHAR(16777216)
);
create or replace TABLE K12_DATA_PLATFORM.BRONZE.ATTENDANCE_BACKUP (
	STUDENT_ID VARCHAR(16777216),
	ATTENDANCE_DATE DATE,
	ATTENDANCE_STATUS VARCHAR(16777216)
);
create or replace TABLE K12_DATA_PLATFORM.BRONZE.ATTENDANCE_PROCESSED_FILES (
	FILE_NAME VARCHAR(16777216) NOT NULL,
	PROCESSED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP()
);
create or replace TABLE K12_DATA_PLATFORM.BRONZE.CAMPUSES (
	CAMPUS_ID VARCHAR(16777216),
	CAMPUS_NAME VARCHAR(16777216),
	CITY VARCHAR(16777216),
	STATE VARCHAR(16777216),
	SOURCE_FILE VARCHAR(16777216),
	LOADED_AT TIMESTAMP_NTZ(9) DEFAULT CURRENT_TIMESTAMP()
);
create or replace TABLE K12_DATA_PLATFORM.BRONZE.STUDENTS (
	STUDENT_ID VARCHAR(16777216),
	CAMPUS_ID VARCHAR(16777216),
	GRADE_LEVEL VARCHAR(16777216),
	ENROLLMENT_DATE DATE,
	STATUS VARCHAR(16777216)
);
create or replace schema K12_DATA_PLATFORM.DATA_DIFF;

create or replace TABLE K12_DATA_PLATFORM.DATA_DIFF.CAMPUS_CHRONIC_ABSENTEEISM_AFTER (
	CAMPUS_ID VARCHAR(16777216),
	TOTAL_STUDENTS NUMBER(18,0),
	CHRONICALLY_ABSENT_STUDENTS NUMBER(13,0),
	CHRONIC_ABSENTEEISM_RATE NUMBER(23,2)
);
create or replace TABLE K12_DATA_PLATFORM.DATA_DIFF.CAMPUS_CHRONIC_ABSENTEEISM_BEFORE (
	CAMPUS_ID VARCHAR(16777216),
	TOTAL_STUDENTS NUMBER(18,0),
	CHRONICALLY_ABSENT_STUDENTS NUMBER(13,0),
	CHRONIC_ABSENTEEISM_RATE NUMBER(23,2)
);
create or replace TABLE K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_AFTER (
	STUDENT_ID VARCHAR(16777216),
	TOTAL_SCHOOL_DAYS NUMBER(18,0),
	PRESENT_DAYS NUMBER(13,0),
	ABSENT_DAYS NUMBER(13,0),
	TARDY_DAYS NUMBER(13,0),
	ATTENDANCE_RATE NUMBER(23,2),
	RISK_LEVEL VARCHAR(6)
);
create or replace TABLE K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_BEFORE (
	STUDENT_ID VARCHAR(16777216),
	TOTAL_SCHOOL_DAYS NUMBER(18,0),
	PRESENT_DAYS NUMBER(13,0),
	ABSENT_DAYS NUMBER(13,0),
	TARDY_DAYS NUMBER(13,0),
	ATTENDANCE_RATE NUMBER(23,2),
	RISK_LEVEL VARCHAR(6)
);
create or replace schema K12_DATA_PLATFORM.GOLD;

create or replace view K12_DATA_PLATFORM.GOLD.CAMPUS_CHRONIC_ABSENTEEISM(
	CAMPUS_ID,
	TOTAL_STUDENTS,
	CHRONICALLY_ABSENT_STUDENTS,
	CHRONIC_ABSENTEEISM_RATE
) as (
    select
    s.campus_id,

    count(*) as total_students,

    sum(
        case
            when r.attendance_rate < 90 then 1
            else 0
        end
    ) as chronically_absent_students,

    round(
        100.0 * sum(
            case
                when r.attendance_rate < 90 then 1
                else 0
            end
        ) / count(*),
        2
    ) as chronic_absenteeism_rate

from K12_DATA_PLATFORM.GOLD.student_attendance_risk r

join K12_DATA_PLATFORM.SILVER.students s
    on r.student_id = s.student_id

group by s.campus_id
  )
/* {"app": "dbt", "dbt_version": "1.13.0b1", "profile_name": "k12_azure_data_platform", "target_name": "dev", "node_id": "model.k12_data_platform.campus_chronic_absenteeism"} */;
create or replace view K12_DATA_PLATFORM.GOLD.CAMPUS_DAILY_ATTENDANCE(
	CAMPUS_ID,
	ATTENDANCE_DATE,
	TOTAL_STUDENTS,
	PRESENT_COUNT,
	ABSENT_COUNT,
	TARDY_COUNT,
	ATTENDANCE_RATE
) as (
    select
    s.campus_id,
    a.attendance_date,

    count(*) as total_students,

    sum(case when a.attendance_status = 'PRESENT' then 1 else 0 end) as present_count,

    sum(case when a.attendance_status = 'ABSENT' then 1 else 0 end) as absent_count,

    sum(case when a.attendance_status = 'TARDY' then 1 else 0 end) as tardy_count,

    round(
        100.0 * sum(case when a.attendance_status = 'PRESENT' then 1 else 0 end)
        / count(*),
        2
    ) as attendance_rate

from K12_DATA_PLATFORM.SILVER.attendance a

join K12_DATA_PLATFORM.SILVER.students s
    on a.student_id = s.student_id

group by
    s.campus_id,
    a.attendance_date
  )
/* {"app": "dbt", "dbt_version": "1.13.0b1", "profile_name": "k12_azure_data_platform", "target_name": "dev", "node_id": "model.k12_data_platform.campus_daily_attendance"} */;
create or replace view K12_DATA_PLATFORM.GOLD.GRADE_ATTENDANCE_SUMMARY(
	GRADE_LEVEL,
	TOTAL_RECORDS,
	PRESENT_COUNT,
	ABSENT_COUNT,
	TARDY_COUNT,
	ATTENDANCE_RATE
) as (
    select
    s.grade_level,

    count(*) as total_records,

    sum(case when a.attendance_status = 'PRESENT' then 1 else 0 end) as present_count,

    sum(case when a.attendance_status = 'ABSENT' then 1 else 0 end) as absent_count,

    sum(case when a.attendance_status = 'TARDY' then 1 else 0 end) as tardy_count,

    round(
        100.0 * sum(case when a.attendance_status = 'PRESENT' then 1 else 0 end)
        / count(*),
        2
    ) as attendance_rate

from K12_DATA_PLATFORM.SILVER.attendance a

join K12_DATA_PLATFORM.SILVER.students s
    on a.student_id = s.student_id

group by s.grade_level
  )
/* {"app": "dbt", "dbt_version": "1.13.0b1", "profile_name": "k12_azure_data_platform", "target_name": "dev", "node_id": "model.k12_data_platform.grade_attendance_summary"} */;
create or replace view K12_DATA_PLATFORM.GOLD.STUDENT_ATTENDANCE_RISK(
	STUDENT_ID,
	TOTAL_SCHOOL_DAYS,
	PRESENT_DAYS,
	ABSENT_DAYS,
	TARDY_DAYS,
	ATTENDANCE_RATE,
	RISK_LEVEL
) as (
    with student_metrics as (

    select
        student_id,

        count(*) as total_school_days,

        sum(case when attendance_status = 'PRESENT' then 1 else 0 end) as present_days,

        sum(case when attendance_status = 'ABSENT' then 1 else 0 end) as absent_days,

        sum(case when attendance_status = 'TARDY' then 1 else 0 end) as tardy_days,

        round(
            100.0 * sum(case when attendance_status = 'PRESENT' then 1 else 0 end)
            / count(*),
            2
        ) as attendance_rate

    from K12_DATA_PLATFORM.SILVER.attendance

    group by student_id
)

select
    student_id,
    total_school_days,
    present_days,
    absent_days,
    tardy_days,
    attendance_rate,

    case
        when attendance_rate < 90 then 'HIGH'
        when attendance_rate < 95 then 'MEDIUM'
        else 'LOW'
    end as risk_level

from student_metrics
  )
/* {"app": "dbt", "dbt_version": "1.13.0b1", "profile_name": "k12_azure_data_platform", "target_name": "dev", "node_id": "model.k12_data_platform.student_attendance_risk"} */;
create or replace schema K12_DATA_PLATFORM.PUBLIC;

create or replace TABLE K12_DATA_PLATFORM.PUBLIC.STUDENTS (
	STUDENT_ID VARCHAR(16777216),
	CAMPUS_ID VARCHAR(16777216),
	GRADE_LEVEL VARCHAR(16777216),
	ENROLLMENT_DATE DATE,
	STATUS VARCHAR(16777216)
);
create or replace schema K12_DATA_PLATFORM.SILVER;

create or replace view K12_DATA_PLATFORM.SILVER.ATTENDANCE(
	STUDENT_ID,
	ATTENDANCE_DATE,
	ATTENDANCE_STATUS
) as (
    select
    trim(student_id) as student_id,
    attendance_date,
    upper(trim(attendance_status)) as attendance_status
from K12_DATA_PLATFORM.BRONZE.attendance
  )
/* {"app": "dbt", "dbt_version": "1.13.0b1", "profile_name": "k12_azure_data_platform", "target_name": "dev", "node_id": "model.k12_data_platform.attendance"} */;
create or replace view K12_DATA_PLATFORM.SILVER.CAMPUSES(
	CAMPUS_ID,
	CAMPUS_NAME,
	CITY,
	STATE,
	SOURCE_FILE,
	LOADED_AT
) as (
    select
    trim(campus_id) as campus_id,
    trim(campus_name) as campus_name,
    trim(city) as city,
    upper(trim(state)) as state,
    source_file,
    loaded_at
from K12_DATA_PLATFORM.BRONZE.campuses
  )
/* {"app": "dbt", "dbt_version": "1.13.0b1", "profile_name": "k12_azure_data_platform", "target_name": "dev", "node_id": "model.k12_data_platform.campuses"} */;
create or replace view K12_DATA_PLATFORM.SILVER.STUDENTS(
	STUDENT_ID,
	CAMPUS_ID,
	GRADE_LEVEL,
	ENROLLMENT_DATE,
	STATUS
) as (
    select
    trim(student_id) as student_id,
    trim(campus_id) as campus_id,
    grade_level,
    enrollment_date,
    upper(trim(status)) as status
from K12_DATA_PLATFORM.BRONZE.students
  )
/* {"app": "dbt", "dbt_version": "1.13.0b1", "profile_name": "k12_azure_data_platform", "target_name": "dev", "node_id": "model.k12_data_platform.students"} */
