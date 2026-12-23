{#-
Analyse 09. Le service domine-t-il davantage le tennis ?
Question : le taux d'aces a-t-il changé selon la surface et la décennie ?
Méthode : circuit principal ATP et WTA, matchs avec statistiques de service (points de service renseignés des deux
          côtés). ace_rate = aces / points de service ; first_serve_in_rate = premières balles dedans / points de service.
Limites : les statistiques de service n'existent pas avant 1991 ; certaines surfaces (moquette) disparaissent ;
          l'ensemble des tournois qui ont des statistiques change avec les décennies.
-#}
select
    tour,
    (season / 10) * 10                                                    as decade,
    surface,
    count(*)                                                              as matches,
    (sum(w_ace + l_ace)::numeric / sum(w_svpt + l_svpt))::numeric(7, 5)   as ace_rate,
    (sum(w_first_in + l_first_in)::numeric / sum(w_svpt + l_svpt))::numeric(7, 5) as first_serve_in_rate
from {{ ref('stg_tennis__tour_matches') }}
where circuit = 'main' and not is_qualifying_round and not is_walkover
  and w_svpt > 0 and l_svpt > 0 and w_ace is not null and l_ace is not null
  and w_first_in is not null and l_first_in is not null and surface is not null
group by tour, (season / 10) * 10, surface
having count(*) >= 200
