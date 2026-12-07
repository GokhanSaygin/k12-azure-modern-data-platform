select
    trim(campus_id) as campus_id,
    trim(campus_name) as campus_name,
    trim(city) as city,
    upper(trim(state)) as state,
    source_file,
    loaded_at
from {{ source('bronze', 'campuses') }}
