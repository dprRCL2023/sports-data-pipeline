# sports-data-pipeline

**FR** | [EN](#english)

Pipeline de données complet et reproductible sur **sept sports ouverts** (tennis, football
américain, baseball, basket, hockey sur glace, Formule 1, cricket) : **Airflow**
(orchestration), **PostgreSQL 16** (entrepôt), **dbt Core** (transformation, tests, analyses),
une **application web en lecture seule** (FastAPI), le tout lancé par Docker Compose.

> **Objectif : montrer comment je gère des données** (ingestion, modélisation,
> qualité, lignage, orchestration, CI) et laisser les visiteurs explorer le résultat.
> Ce n'est pas un produit et rien n'est vendu.
> **Les données ne sont pas redistribuées** : ce dépôt ne contient que du code, et
> l'application n'affiche que des agrégats. Chaque source est téléchargée à
> l'exécution, sur votre machine, sous sa propre licence (voir le tableau et
> [NOTICE.md](NOTICE.md)). Les sources tennis et Formule 1 sont non commerciales et à partage
> identique : ce projet est une vitrine non commerciale.

## Ce que contient la phase 2

* 7 sports, environ **0,9 million de lignes sources** dans l'entrepôt (tennis 602 042 matchs
  du circuit depuis 1968, baseball, basket NBA/ABA, hockey NHL, 1 172 courses de F1, 23 661
  matchs de cricket, NFL depuis 1999 avec les statistiques des joueurs). Chiffres exacts et
  tailles : [docs/SOURCES_PHASE2.md](docs/SOURCES_PHASE2.md).
* Un grain commun « un match » (`int_matchs_tous_sports`, six sports à deux camps) et
  **12 analyses** SQL documentées, avec une phrase de conclusion calculée par SQL (jamais
  écrite à la main) : [docs/ANALYSES.md](docs/ANALYSES.md).
* Une **application web** : accueil (volumes, fraîcheur), explorateur par sport, comparateur
  entre sports, analyses, et la page « Comment c'est construit » (schéma, tests dbt et leurs
  résultats, lignage).
* 341 modèles et tests dbt (jeux synthétiques), 74 tests Python (dont 26 d'intégration).

## Architecture

```mermaid
flowchart LR
    subgraph Sources["Sources ouvertes (téléchargées à l'exécution)"]
        T[Tennis: Sackmann]
        N[NFL: nflverse]
        B[Baseball: Retrosheet + Lahman]
        K[Basket: FiveThirtyEight]
        H[Hockey: SportsDataverse]
        F[F1: Jolpica]
        C[Cricket: Cricsheet]
    end
    subgraph Airflow
        M[sports_master_daily 05:00] --> D["7 DAG sport<br/>download, load_raw, freshness, dbt_build"]
        D --> X[dbt_cross_sport] --> P1[publish_dbt_metadata_cross] --> A[dbt_analyses] --> P[publish_dbt_metadata] --> Docs[dbt docs]
    end
    subgraph Warehouse["PostgreSQL 16"]
        R[raw_*: tout en texte, idempotent]
        S[staging: typage, nettoyage]
        I[intermediate: grain commun un match]
        MA[marts + analyses]
        ME[meta: tests et lignage]
        R --> S --> I --> MA
        S --> MA
    end
    Sources -->|requests, retries, User-Agent honnête| R
    P --> ME
    Airflow -. dbt build, tests .-> Warehouse
    MA & ME -->|rôle sports_app, lecture seule| App["Application web FastAPI<br/>127.0.0.1:8000"]
```

Chaque DAG sport : `download` -> `load_raw` -> `dbt_source_freshness` -> `dbt_build` ->
`publish_dbt_metadata` (3 réessais, délai exponentiel). Le DAG maître déclenche les sept DAG
sport (parallélisme Airflow fixé à 16), puis le mart transversal, les analyses, la
documentation dbt et la publication des résultats de tests vers le schéma `meta`. Si un sport
échoue, le mart transversal et les analyses ne sont pas construits : ils ne mélangent jamais
des données fraîches et à moitié à jour.

## Lancement

Prérequis : Docker Desktop (6 Go de RAM libres conseillés avec Airflow ; l'entrepôt et
l'application seuls tiennent dans moins de 1 Go).

```bash
cp .env.example .env              # mots de passe LOCAUX par défaut, à changer si besoin
docker compose up -d --build      # entrepôt, Airflow (métadonnées, webserver, scheduler), application
# ouvrir http://127.0.0.1:8080 (admin / mot de passe de .env), déclencher sports_master_daily
# puis l'application : http://127.0.0.1:8000
```

Tout est lié à `127.0.0.1`. Entrepôt : `psql -h 127.0.0.1 -p 5433 -U sports warehouse`.
dbt seul : `docker compose run --rm dbt build`. Tranches pour une petite machine
(`BASEBALL_FROM_YEAR`, `TENNIS_FROM_YEAR`, `NFL_STATS_FROM_YEAR`, `F1_FROM_YEAR`) : voir `.env.example`.
Premier chargement complet : plusieurs centaines de Mo à télécharger (F1 : environ 450 appels
à l'API, soit un peu moins d'une heure à cause de la limite de 500 appels par heure).

### Essai sans Airflow, avec des données synthétiques

`scripts/load_synthetic.sh` génère de petits jeux inventés pour les sept sports, les charge dans
une base **séparée** (`warehouse_synthetic`, créée au besoin : vos vraies données ne sont jamais
écrasées) et lance `dbt build` :

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
cp .env.example .env && docker compose up -d warehouse   # PostgreSQL local, port 5433
scripts/load_synthetic.sh                                # lit .env (host 127.0.0.1, port 5433)
```

## Sources, licences, attribution

Licences relues dans les dépôts ou sites des sources le 2026-12-23. Détail, tailles et ce qui
n'a pas été retenu : [docs/SOURCES_PHASE2.md](docs/SOURCES_PHASE2.md) et [NOTICE.md](NOTICE.md).

| Sport | Source | Licence | Attribution obligatoire |
|---|---|---|---|
| Tennis | Jeff Sackmann / Tennis Abstract : résultats ATP, WTA, Challenger, joueurs, et [Match Charting Project](https://github.com/JeffSackmann/tennis_MatchChartingProject) | CC BY-NC-SA 4.0 : non commercial, partage à l'identique | Oui : Jeff Sackmann / Tennis Abstract |
| Football américain | [nflverse-data](https://github.com/nflverse/nflverse-data) (matchs, équipes, joueurs, statistiques de saison) | CC BY 4.0 | Oui : "nflverse", modifications signalées |
| Baseball | [Retrosheet](https://www.retrosheet.org/gamelogs/index.html) (journaux de matchs) et Lahman Baseball Database | Retrosheet : usage libre avec l'avis ci-dessous ; Lahman : CC BY-SA 3.0 | Oui : avis Retrosheet, "Lahman Baseball Database, SABR" |
| Basket | FiveThirtyEight `nba-elo` (NBA et ABA, 1946-2015) | CC BY 4.0 | Oui : FiveThirtyEight, Basketball-Reference |
| Hockey | SportsDataverse, calendrier et scores NHL | CC BY 4.0 (compilation) ; conditions de l'API NHL pour les faits d'origine | Oui : SportsDataverse |
| Formule 1 | [Jolpica F1](https://github.com/jolpica/jolpica-f1) (suite d'Ergast) | CC BY-NC-SA 4.0, usage non commercial | Oui : Jolpica F1 |
| Cricket | [Cricsheet](https://cricsheet.org) | ODC Attribution 1.0 | Oui : Cricsheet |

> **Avis Retrosheet** : The information used here was obtained free of charge from and is
> copyrighted by Retrosheet. Interested parties may contact Retrosheet at
> www.retrosheet.org.

Chaque source est appelée poliment (User-Agent explicite, retries avec respect de
`Retry-After`, pause entre appels, limite de Jolpica respectée). Retrosheet n'a pas répondu depuis
le serveur de développement : voir « Ce qui est chargé ».

## Ce qui est chargé, et ce qui ne l'est pas

Mesuré le 2026-12-23 sur le serveur de développement (3,8 Go de RAM, 6 Go de disque libres,
plafond de 3 Go de données) :

| Sport | Chargé | Ce qui manque et comment l'avoir |
|---|---|---|
| Tennis | 602 042 matchs ATP, WTA, Challenger depuis 1968 ; 137 483 joueurs ; 12 439 matchs annotés | Futures/ITF (211 Mo) et classements (131 Mo) : non chargés, volontairement |
| Football américain | 7 548 matchs, 26 513 joueurs, 51 432 lignes joueur-saison (1999-2026) | play by play (2,5 Go) : non chargé |
| Baseball | Lahman complet (1871-2025) ; journaux Retrosheet **1871-1965 et 2023-2025** (110 745 matchs) | **1966-2022 manquent** : `www.retrosheet.org` ne répondait plus depuis le serveur. Sur un PC : laisser `BASEBALL_FROM_YEAR` vide et relancer le DAG `sports_baseball` |
| Basket | 63 157 matchs (1947-2015) | fichier figé par FiveThirtyEight, rien de plus récent |
| Hockey | 23 240 matchs (2010-2027, dont 744 à venir) | scores et calendrier seulement |
| Formule 1 | 1 172 courses, 26 379 résultats, 3 131 classements | tours, arrêts aux stands : non chargés (limite de l'API) |
| Cricket | 23 661 matchs, 52 328 manches | détail balle par balle : réduit aux totaux |

Les analyses sur le baseball dépendent de ce trou : elles sont recalculées toutes seules dès
que les saisons manquantes sont chargées.

## Couches dbt

| Couche | Rôle | Dossier |
|---|---|---|
| `raw_<sport>` | texte brut, idempotent (`_source_file`, `_loaded_at`) | `ingestion/` |
| `staging` | typage, nettoyage, lignes rejetées auditées (malformées ou doublons) | `dbt/models/staging/` |
| `intermediate` | grain commun "un match" pour les sports à deux camps | `dbt/models/intermediate/` |
| `marts` | tables par sport, `mart_saisons_tous_sports`, `mart_statut_sports` | `dbt/models/marts/` |
| `analyses` | 12 analyses `an_*` et `analysis_conclusions` | `dbt/models/analyses/` |
| `meta` | résultats des tests et lignage, écrits par `scripts/publish_dbt_metadata.py` | schéma SQL |

Nommage : `stg_<sport>__<entité>`, `int_<sujet>`, `mart_<sport>_<sujet>`, `an_NN_<sujet>`.

Périmètre du mart transversal : tennis (circuit principal et Challenger, qualifications et
forfaits exclus), football américain (tous les matchs joués), baseball (saison régulière),
basket, hockey et cricket. La Formule 1 n'a pas de match à deux camps : elle a ses propres
marts et ses propres analyses.

## Application web

`app/` : FastAPI et pages HTML/JS sans dépendance externe (rien n'est chargé depuis Internet).
Interface pensée pour le téléphone d'abord, en français et en anglais (bouton FR/EN), thème clair
ou sombre selon l'appareil, polices système, sans liste déroulante (cartes et pastilles cliquables).
Captures : [accueil](docs/screens/mobile-accueil-390x844.png),
[lignage](docs/screens/mobile-lignage-390x844.png),
[analyses sur ordinateur](docs/screens/desktop-analyses-1440x900.png).
**Pourquoi FastAPI plutôt que Streamlit** : image plus légère (trois dépendances Python),
pas de session côté serveur, et des routes qu'on peut tester une par une (`tests/test_app.py`).

Sécurité : rôle PostgreSQL `sports_app` en lecture seule (`default_transaction_read_only`,
`statement_timeout` de 8 s) qui ne voit que les schémas `marts`, `analyses` et `meta` (ni les
tables brutes, ni le staging) ; requêtes paramétrées, filtres et colonnes pris dans un
catalogue fixe, 500 lignes au plus par réponse pour l'exploration et les analyses (5 000 points au plus pour
`/api/compare` ; `/api/lineage` renvoie le graphe complet, de taille fixe ; `/api/quality/{modèle}`
200 tests au plus) ; au-delà de 5 requêtes simultanées l'appli répond 503 ; conteneur en lecture seule, utilisateur non
root, `cap_drop ALL` ; port lié à `127.0.0.1`, pas d'authentification (usage local).

## Documentation dbt

Localement : `cd dbt && dbt docs generate && dbt docs serve`. En ligne : le workflow
`Docs` (`.github/workflows/docs.yml`) publie la documentation dbt sur GitHub Pages ; il se déclenche
à chaque push sur `main` ou manuellement (`workflow_dispatch`), pas sur une pull request
(jeux synthétiques, aucun secret). **Activation, une seule fois** : `Settings > Pages > Source: GitHub Actions`.

## Ce qui est testé, et ce qui ne l'est pas

Testé pour de vrai, sur le serveur de développement :

* dbt sur **données réelles** des sept sports : `dbt build` complet vert, sauf un avertissement
  attendu (lignes de statistiques de tennis sans match correspondant) ;
* dbt sur **jeux synthétiques** (7 sports, défauts plantés exprès) : 341 modèles et tests verts ;
* application démarrée pour de vrai contre PostgreSQL (uvicorn, `curl` sur 127.0.0.1, puis navigateur) :
  accueil, explorateur, comparateur, analyses, « Comment c'est construit » ; le rôle `sports_app`
  refuse l'écriture et la lecture des tables brutes ;
* Python : ruff vert, tests unitaires sans réseau (ingestion, application, extraction du lignage)
  et tests d'intégration contre l'entrepôt réel (`APP_INTEGRATION=1`).

**Non testé** : Airflow en marche (webserver, scheduler, déclenchement des DAG : seule l'analyse
statique des 8 DAG a tourné), `docker compose up` complet et construction des images
(Docker indisponible sur le serveur de développement), la publication GitHub Pages (workflow `Docs`).
Les commandes que les DAG appellent (ingestion, dbt) ont été exécutées pour de vrai.

### Les cinq jobs de la CI

Le workflow `CI` (`.github/workflows/ci.yml`) se déclenche sur les pull requests et les push sur
`main`. Dans l'onglet Actions, ses jobs portent ces identifiants :

| Job | Rôle |
| --- | --- |
| `lint-and-unit` | ruff, compilation Python, tests unitaires sans base ni réseau, validation `docker compose config`, analyse statique des DAG |
| `dags-import` | installation d'Airflow 2.11.0, puis vrai import de tous les DAG (sans les exécuter) |
| `dbt-build` | intégration sur PostgreSQL 16 avec données synthétiques : chargement, idempotence, dbt et sa documentation (sans publication) |
| `app-smoke` | sur son propre entrepôt synthétique : test de l'application et de son rôle en lecture seule |
| `app-image` | construction de l'image Docker de l'application web |

Contrôle local rapide, depuis la racine, avec Python 3.12, les dépendances de
`requirements-dev.txt` installées et `APP_INTEGRATION` non définie :

```bash
ruff check .
python -m compileall -q ingestion airflow scripts tests app
pytest -q
python scripts/check_dags_static.py
```

Ce sous-ensemble de `lint-and-unit` n'équivaut pas à la CI : il omet notamment la validation
Compose, l'import réel des DAG, l'intégration PostgreSQL et la construction de l'image.

## Licence

Code : [MIT](LICENSE). Données : licences des sources, non redistribuées ([NOTICE.md](NOTICE.md)).

---

## English

A complete, reproducible data pipeline on **seven open sports datasets** (tennis, American
football, baseball, basketball, ice hockey, Formula 1, cricket): **Airflow** (orchestration),
**PostgreSQL 16** (warehouse), **dbt Core** (transformation, tests, analyses), a **read-only web
application** (FastAPI), started with Docker Compose.

> **Goal: to show how I handle data** (ingestion, modelling, quality, lineage, orchestration, CI)
> and let visitors explore the result. It is not a product and nothing is sold.
> **No data is redistributed**: this repository holds code only and the application shows
> aggregates only. Each source is downloaded at run time, on your machine, under its own
> licence (see [NOTICE.md](NOTICE.md)). The tennis and Formula 1 sources are non-commercial and
> share-alike, so this is a non-commercial showcase.

### What phase 2 contains

* 7 sports, about 0.9 million source rows in the warehouse (exact figures and sizes:
  [docs/SOURCES_PHASE2.md](docs/SOURCES_PHASE2.md)).
* A common grain "one match" (six two-sided sports) and **12 documented SQL analyses**, each with
  a conclusion sentence **computed by SQL**, never typed by hand: [docs/ANALYSES.md](docs/ANALYSES.md).
* A **web application**: home (volumes, freshness), per-sport explorer, cross-sport comparison,
  analyses, and a "How it is built" page (diagram, dbt tests and their results, lineage).
* 341 dbt models and tests (synthetic sets), 74 Python tests (26 of them integration tests).

### Architecture

Same diagram as in the French section above. Sources are downloaded politely into `raw_<sport>`
tables (text, idempotent loads). Airflow runs one DAG per sport (`download`, `load_raw`,
`dbt_source_freshness`, `dbt_build`, `publish_dbt_metadata`) and a master DAG
`sports_master_daily` (05:00) that triggers the seven sport DAGs, then builds the cross-sport mart
and the analyses only if all seven succeeded, generates the dbt docs and publishes test results
and lineage to the `meta` schema that the web application reads.

### Run it

Requires Docker Desktop (6 GB of free RAM recommended with Airflow; warehouse and application
alone fit in less than 1 GB).

```bash
cp .env.example .env              # LOCAL default passwords, change them if the machine is shared
docker compose up -d --build      # warehouse, Airflow (metadata, webserver, scheduler), application
# open http://127.0.0.1:8080 (admin / password from .env), trigger sports_master_daily
# then the application: http://127.0.0.1:8000
```

Everything is bound to `127.0.0.1`. Warehouse: `psql -h 127.0.0.1 -p 5433 -U sports warehouse`.
Slices for a small machine: see `.env.example`. A first full load downloads several hundred MB
(Formula 1: about 450 API calls, a little under an hour because of the 500 calls per hour limit).

Without Airflow, on synthetic data: `scripts/load_synthetic.sh` (separate database
`warehouse_synthetic`, your real data is never overwritten).

### Sources and licences

Licences read in the source repositories or websites on 2026-12-23. Details, sizes and what was
rejected: [docs/SOURCES_PHASE2.md](docs/SOURCES_PHASE2.md), [NOTICE.md](NOTICE.md).

| Sport | Source | Licence | Attribution required |
|---|---|---|---|
| Tennis | Jeff Sackmann / Tennis Abstract: ATP, WTA, Challenger results, players, and the [Match Charting Project](https://github.com/JeffSackmann/tennis_MatchChartingProject) | CC BY-NC-SA 4.0: non-commercial, share-alike | Yes: Jeff Sackmann / Tennis Abstract |
| American football | [nflverse-data](https://github.com/nflverse/nflverse-data) (games, teams, players, season stats) | CC BY 4.0 | Yes: "nflverse", changes indicated |
| Baseball | [Retrosheet](https://www.retrosheet.org/gamelogs/index.html) game logs and the Lahman Baseball Database | Retrosheet: free use with the notice below; Lahman: CC BY-SA 3.0 | Yes: Retrosheet notice, "Lahman Baseball Database, SABR" |
| Basketball | FiveThirtyEight `nba-elo` (NBA and ABA, 1946-2015) | CC BY 4.0 | Yes: FiveThirtyEight, Basketball-Reference |
| Ice hockey | SportsDataverse NHL schedule and scores | CC BY 4.0 (compilation); NHL API terms for the underlying facts | Yes: SportsDataverse |
| Formula 1 | [Jolpica F1](https://github.com/jolpica/jolpica-f1) (successor of Ergast) | CC BY-NC-SA 4.0, non-commercial | Yes: Jolpica F1 |
| Cricket | [Cricsheet](https://cricsheet.org) | ODC Attribution 1.0 | Yes: Cricsheet |

> **Retrosheet notice**: The information used here was obtained free of charge from and is
> copyrighted by Retrosheet. Interested parties may contact Retrosheet at
> www.retrosheet.org.

### What is loaded, and what is not

Measured on 2026-12-23 on the development server (3.8 GB RAM, 6 GB free disk, 3 GB cap on data).
The full table is in the French section. Main gaps: **Retrosheet seasons 1966-2022 are missing**
(`www.retrosheet.org` stopped answering from the server; on a PC leave `BASEBALL_FROM_YEAR`
empty and run the `sports_baseball` DAG), tennis Futures/ITF files and rankings, NFL play by play
(2.5 GB), F1 laps and pit stops, cricket ball-by-ball detail. The baseball analyses recompute
themselves once the missing seasons are loaded.

### Web application

`app/`: FastAPI and plain HTML/JS with no external dependency (nothing is loaded from the
Internet). Mobile-first interface in French and English (FR/EN button), light or dark theme
following the device, system fonts, no drop-down list (clickable cards and chips). Screenshots:
[home](docs/screens/mobile-accueil-390x844.png), [lineage](docs/screens/mobile-lignage-390x844.png),
[analyses on desktop](docs/screens/desktop-analyses-1440x900.png).
**Why FastAPI rather than Streamlit**: a lighter image (three Python dependencies), no server-side session, and routes that can be tested one by one. Security: a read-only
PostgreSQL role (`sports_app`, `default_transaction_read_only`, 8 s statement timeout) that sees
only `marts`, `analyses` and `meta` (no raw or staging table); parameterised queries with
filters and columns taken from a fixed catalogue; at most 500 rows per response for exploration and
analyses (at most 5,000 points for `/api/compare`; `/api/lineage` returns the whole graph, whose size is
fixed; `/api/quality/{model}` at most 200 tests); beyond 5 simultaneous requests the app answers 503; read-only
container, non-root user, `cap_drop ALL`; port bound to `127.0.0.1`, no authentication (local use).

### Tested / not tested

Tested for real on the development server: full `dbt build` on **real data** for the seven sports
(green, with one expected warning), on **synthetic data** with planted defects (341 models and
tests green), the application started against PostgreSQL (uvicorn, `curl`, then a browser; the
read-only role refuses writes and raw tables), ruff, unit and integration tests.
**Not tested**: Airflow actually running (only static analysis of the 8 DAGs), a full
`docker compose up` including image builds (no Docker on the development server), the GitHub
Pages publication (`Docs` workflow, triggered on `main` only). The CI workflow runs on every pull
request: read its state in the repository's Actions tab.

### Layout

```
airflow/dags/   one DAG per sport + master DAG      ingestion/   one module per sport
dbt/            staging, intermediate, marts, analyses, tests   app/   FastAPI + static pages
docker/         Airflow, dbt and app images          scripts/     synthetic load, checks, lineage publishing
docs/           sources, analyses                    .github/     CI and docs publishing
```
