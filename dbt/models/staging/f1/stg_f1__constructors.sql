select
    constructor_id,
    name              as constructor_name,
    nationality
from {{ source('raw_f1', 'constructors') }}
