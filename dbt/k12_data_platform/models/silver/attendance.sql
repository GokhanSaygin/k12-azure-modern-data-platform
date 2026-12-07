select
    trim(student_id) as student_id,
    attendance_date,
    upper(trim(attendance_status)) as attendance_status
from {{ source('bronze', 'attendance') }}
