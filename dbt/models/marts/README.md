# marts

Consumer-facing tables (materialised as tables, schema `marts`).

| Sport | Tables |
|---|---|
| tennis | `mart_tennis_saisons_surfaces`, `mart_tennis_joueurs` |
| nfl | `mart_nfl_saisons`, `mart_nfl_resultats_equipes` |
| baseball | `mart_baseball_saisons`, `mart_baseball_equipes_saisons` |
| all | `mart_saisons_tous_sports`: one row per (sport, season) with `nb_matchs`, `nb_entites`,
  `matchs_par_entite` (the common indicator), first and last match date |

Example control query:

```sql
select sport, count(*) as seasons, sum(nb_matchs) as matches
from marts.mart_saisons_tous_sports group by 1 order by 1;
```
