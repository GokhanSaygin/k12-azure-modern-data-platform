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

from {{ ref('attendance') }} a

join {{ ref('students') }} s
    on a.student_id = s.student_id

group by s.grade_level
