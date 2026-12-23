{#-
The source changed the wording of lapped cars ("+1 Lap" until 2022, "Lapped" since 2023). A status that
mentions a lap but is not counted as finished means a new wording slipped through: the test fails
and shows it. Rows returned = failures.
-#}
select status, count(*) as entries
from {{ ref('stg_f1__results') }}
where not finished
  and status ~* '(^lapped$|^\+?[0-9]+ laps?$)'
group by status
