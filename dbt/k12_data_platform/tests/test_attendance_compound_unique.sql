select
    student_id,
    attendance_date,
    count(*) as record_count
from {{ ref('attendance') }}
group by
    student_id,
    attendance_date
having count(*) > 1
