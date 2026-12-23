{#-
Un seul champion par saison et par compétition (competition, season est une clé). Un doublon vient d'une
source qui compte deux champions la même année (les ligues noires de Lahman comptaient 11 saisons à deux
champions dans les World Series). Lignes renvoyées = échecs.
-#}
select competition, seasons, distinct_seasons
from {{ ref('an_05_regularite_champions') }}
where seasons <> distinct_seasons
