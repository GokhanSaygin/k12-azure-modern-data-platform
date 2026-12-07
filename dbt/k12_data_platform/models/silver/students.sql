select
    trim(student_id) as student_id,
    trim(campus_id) as campus_id,
    grade_level,
    enrollment_date,
    upper(trim(status)) as status
from {{ source('bronze', 'students') }}
