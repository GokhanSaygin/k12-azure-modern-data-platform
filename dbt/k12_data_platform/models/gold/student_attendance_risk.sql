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

    from {{ ref('attendance') }}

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