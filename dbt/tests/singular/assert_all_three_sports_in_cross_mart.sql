{#- The cross-sport mart must cover the 3 sports. -#}
select count(distinct sport) as nb_sports
from {{ ref('mart_saisons_tous_sports') }}
having count(distinct sport) < 3
