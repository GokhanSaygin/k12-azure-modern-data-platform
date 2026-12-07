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

from {{ ref('student_attendance_risk') }} r

join {{ ref('students') }} s
    on r.student_id = s.student_id

group by s.campus_id
