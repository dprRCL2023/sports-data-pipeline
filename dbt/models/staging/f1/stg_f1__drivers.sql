select
    driver_id,
    trim(given_name || ' ' || family_name)     as driver_name,
    nullif(date_of_birth, '')::date            as date_of_birth,
    nationality
from {{ source('raw_f1', 'drivers') }}
