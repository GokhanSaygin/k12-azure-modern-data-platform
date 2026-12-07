/* ============================================================
   K-12 MODERN DATA PLATFORM
   PHASE 9 — DATAFOLD-STYLE DATA DIFF & IMPACT ANALYSIS

   Purpose:
   Demonstrate how a business-rule change affects upstream data
   and whether that change impacts a downstream model.

   NOTE:
   Datafold Cloud was not deployed because current access is
   enterprise-oriented. This demo implements the underlying
   Data Diff and impact-analysis concepts directly in Snowflake.
   ============================================================ */


/* ============================================================
   STEP 1 — BASELINE
   Show the original student risk distribution.
   ============================================================ */

SELECT
    RISK_LEVEL,
    COUNT(*) AS STUDENT_COUNT
FROM K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_BEFORE
GROUP BY RISK_LEVEL
ORDER BY RISK_LEVEL;


/*
Expected BEFORE result:

HIGH    = 1,021
MEDIUM  = 4,436
LOW     = 4,543
TOTAL   = 10,000
*/


/* ============================================================
   STEP 2 — AFTER BUSINESS-RULE CHANGE
   Show the simulated result after changing the risk thresholds.

   Original:
       < 90%  = HIGH
       < 95%  = MEDIUM
       >= 95% = LOW

   Simulated:
       < 92%  = HIGH
       < 96%  = MEDIUM
       >= 96% = LOW
   ============================================================ */

SELECT
    RISK_LEVEL,
    COUNT(*) AS STUDENT_COUNT
FROM K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_AFTER
GROUP BY RISK_LEVEL
ORDER BY RISK_LEVEL;


/*
Expected AFTER result:

HIGH    = 2,716
MEDIUM  = 2,741
LOW     = 4,543
TOTAL   = 10,000
*/


/* ============================================================
   STEP 3 — DATA DIFF SUMMARY
   Count how many student records changed classification.
   ============================================================ */

SELECT
    COUNT(*) AS CHANGED_STUDENTS
FROM K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_BEFORE b
JOIN K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_AFTER a
    ON b.STUDENT_ID = a.STUDENT_ID
WHERE b.RISK_LEVEL <> a.RISK_LEVEL;


/*
Expected result:

CHANGED_STUDENTS = 1,695

Important:
The dataset still contains 10,000 rows,
but 1,695 business classifications changed.
*/


/* ============================================================
   STEP 4 — ROW-LEVEL DATA DIFF
   Show examples of exactly which records changed.
   ============================================================ */

SELECT
    b.STUDENT_ID,
    b.ATTENDANCE_RATE,
    b.RISK_LEVEL AS BEFORE_RISK,
    a.RISK_LEVEL AS AFTER_RISK
FROM K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_BEFORE b
JOIN K12_DATA_PLATFORM.DATA_DIFF.STUDENT_ATTENDANCE_RISK_AFTER a
    ON b.STUDENT_ID = a.STUDENT_ID
WHERE b.RISK_LEVEL <> a.RISK_LEVEL
ORDER BY b.ATTENDANCE_RATE
LIMIT 20;


/*
This demonstrates that Data Diff is more than a row-count check.

Row count:
BEFORE = 10,000
AFTER  = 10,000

But:
1,695 students changed from MEDIUM to HIGH risk.
*/


/* ============================================================
   STEP 5 — DOWNSTREAM IMPACT ANALYSIS

   Dependency:

   student_attendance_risk
              |
              v
   campus_chronic_absenteeism

   Question:
   Did the upstream change alter the downstream campus KPIs?
   ============================================================ */

SELECT
    b.CAMPUS_ID,

    b.TOTAL_STUDENTS
        AS BEFORE_TOTAL_STUDENTS,

    a.TOTAL_STUDENTS
        AS AFTER_TOTAL_STUDENTS,

    b.CHRONICALLY_ABSENT_STUDENTS
        AS BEFORE_CHRONIC,

    a.CHRONICALLY_ABSENT_STUDENTS
        AS AFTER_CHRONIC,

    b.CHRONIC_ABSENTEEISM_RATE
        AS BEFORE_RATE,

    a.CHRONIC_ABSENTEEISM_RATE
        AS AFTER_RATE

FROM K12_DATA_PLATFORM.DATA_DIFF.CAMPUS_CHRONIC_ABSENTEEISM_BEFORE b

JOIN K12_DATA_PLATFORM.DATA_DIFF.CAMPUS_CHRONIC_ABSENTEEISM_AFTER a
    ON b.CAMPUS_ID = a.CAMPUS_ID

WHERE
       b.TOTAL_STUDENTS <> a.TOTAL_STUDENTS
    OR b.CHRONICALLY_ABSENT_STUDENTS
       <> a.CHRONICALLY_ABSENT_STUDENTS
    OR b.CHRONIC_ABSENTEEISM_RATE
       <> a.CHRONIC_ABSENTEEISM_RATE;


/*
Expected result:

0 changed rows

WHY?

The upstream RISK_LEVEL changed.

However, campus_chronic_absenteeism does not use RISK_LEVEL.

It calculates chronic absenteeism directly from:

ATTENDANCE_RATE < 90

ATTENDANCE_RATE did not change.

Therefore:

1,695 upstream records changed
            |
            v
0 downstream campus KPI rows changed
*/


/* ============================================================

   "A model dependency does not necessarily mean that every
   upstream change creates a downstream data impact.

   Data Diff helps identify what values actually changed,
   while impact analysis helps determine whether those changes
   propagate to downstream models."
   ============================================================ */