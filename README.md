# sports-data-pipeline

**FR** | [EN](#english)

Pipeline de données complet et reproductible sur trois sports ouverts (tennis,
football américain, baseball) : **Airflow** (orchestration), **PostgreSQL 16**
(entrepôt), **dbt Core** (transformation et tests), le tout lancé par Docker Compose.

> **Objectif : montrer comment je gère des données** (ingestion, modélisation,
> qualité, orchestration, CI). Ce n'est pas un produit et rien n'est vendu.
> **Les données ne sont pas redistribuées** : ce dépôt ne contient que du code. Chaque
> source est téléchargée à l'exécution, sur votre machine, sous sa propre licence
> (voir le tableau et [NOTICE.md](NOTICE.md)). La source tennis est non commerciale et à
> partage identique : ce projet est une vitrine non commerciale.

## Architecture

```mermaid
flowchart LR
    subgraph Sources["Sources ouvertes (téléchargées à l'exécution)"]
        T[Tennis: Match Charting Project]
        N[NFL: nflverse]
        B[Baseball: Retrosheet]
    end
    subgraph Airflow
        M[sports_master_daily 05:00] --> DT[sports_tennis]
        M --> DN[sports_nfl]
        M --> DB[sports_baseball]
        DT & DN & DB --> X[dbt_cross_sport] --> Docs[dbt docs]
    end
    subgraph Warehouse["PostgreSQL 16"]
        R[raw_tennis / raw_nfl / raw_baseball<br/>tout en texte, idempotent]
        S[staging: typage, nettoyage]
        I[intermediate: grain commun un match]
        K[marts: 2 tables par sport + mart_saisons_tous_sports]
        R --> S --> I --> K
        S --> K
    end
    T & N & B -->|requests, retries, User-Agent honnête| R
    Airflow -. dbt build, tests .-> Warehouse
```

Chaque DAG sport : `download` -> `load_raw` -> `dbt_source_freshness` -> `dbt_build`
(3 réessais, soit 4 essais au total, avec délai exponentiel). Le DAG maître déclenche les
trois DAG sport (en parallèle tant que l'ordonnanceur a des places libres : le
parallélisme Airflow est fixé à 8), puis le mart transversal `mart_saisons_tous_sports`
(seulement si les trois ont réussi).

La fraîcheur dbt est mesurée sur la date de chargement (`_loaded_at`) : elle prouve que
l'ingestion a tourné récemment, pas que la source contient des matchs récents.

## Lancement en 3 commandes

Prérequis : Docker Desktop (4 Go de RAM libres conseillés pour Airflow).

```bash
cp .env.example .env              # mots de passe LOCAUX par défaut, à changer si besoin
docker compose up -d --build      # entrepôt, métadonnées Airflow, webserver, scheduler
# puis ouvrir http://127.0.0.1:8080 (admin / mot de passe de .env) et déclencher sports_master_daily
```

Tout est lié à `127.0.0.1` (rien n'est exposé sur le réseau). Entrepôt :
`psql -h 127.0.0.1 -p 5433 -U sports warehouse`. dbt seul : `docker compose run --rm dbt build`.

### Essai sans Airflow, avec des données synthétiques

`scripts/load_synthetic.sh` génère de petits jeux inventés, les charge dans une base
**séparée** (`warehouse_synthetic`, créée au besoin : vos vraies données ne sont jamais
écrasées) et lance `dbt build`. Il faut un PostgreSQL et les dépendances Python :

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
cp .env.example .env && docker compose up -d warehouse   # PostgreSQL local, port 5433
scripts/load_synthetic.sh                                # lit .env (host 127.0.0.1, port 5433)
```

## Sources, licences, attribution

Licences relues dans les dépôts des sources le 2026-12-23.

| Sport | Source | Licence | Attribution obligatoire |
|---|---|---|---|
| Tennis | [Match Charting Project](https://github.com/JeffSackmann/tennis_MatchChartingProject) (Jeff Sackmann, Tennis Abstract) | CC BY-NC-SA 4.0 : non commercial, partage à l'identique | Oui : "The Tennis Abstract Match Charting Project" |
| Football américain | [nflverse-data](https://github.com/nflverse/nflverse-data) (releases `schedules`, `teams`) | CC BY 4.0 | Oui : "nflverse", modifications signalées |
| Baseball | [Retrosheet](https://www.retrosheet.org/gamelogs/index.html) (game logs) | Usage libre si l'avis Retrosheet est affiché | Oui : avis ci-dessous |

> **Avis Retrosheet** : The information used here was obtained free of charge from and is
> copyrighted by Retrosheet. Interested parties may contact Retrosheet at
> www.retrosheet.org.

Remplacements décidés à la vérification : `JeffSackmann/tennis_atp` répond 404, remplacé par
le Match Charting Project du même auteur ; Lahman (miroir GitHub 404, téléchargement
officiel par navigateur) remplacé par Retrosheet. Formule 1 (Jolpica) : non incluse en v1.
Chaque source est appelée poliment (pause d'une seconde, User-Agent explicite, retries
avec respect de `Retry-After`).

## Couches dbt

| Couche | Rôle | Dossier |
|---|---|---|
| `raw_<sport>` | texte brut, idempotent (`_source_file`, `_loaded_at`) | `ingestion/` |
| `staging` | typage, nettoyage, lignes rejetées auditées (malformées ou doublons) | `dbt/models/staging/` |
| `intermediate` | grain commun "un match" pour tous les sports | `dbt/models/intermediate/` |
| `marts` | 2 tables par sport + `mart_saisons_tous_sports` | `dbt/models/marts/` |

Nommage : `stg_<sport>__<entité>`, `int_<sujet>`, `mart_<sport>_<sujet>`. Un README par couche.

Périmètre du mart transversal : le football américain compte les matchs joués de tous types
(saison régulière et phase finale), le baseball les journaux de matchs de saison régulière,
le tennis seulement les matchs annotés du Match Charting Project (un échantillon, pas tout
le circuit). `matchs_par_entite` est le nombre moyen de matchs par joueur ou équipe et par
saison (environ 162 en baseball).

## Documentation dbt

Localement : `cd dbt && dbt docs generate && dbt docs serve`.

En ligne : le workflow `.github/workflows/docs.yml` publie la documentation dbt (graphe de
dépendances, modèles, tests) sur GitHub Pages à chaque push sur `main`. Elle est construite
sur les **jeux synthétiques** : aucune donnée n'est téléchargée et aucun secret n'est utilisé.
**Activation, une seule fois** : dans le dépôt GitHub, `Settings > Pages > Source: GitHub Actions`.

## Ce qui est testé, et ce qui ne l'est pas

Testé (jeux synthétiques en local, 108 modèles et tests dbt verts ; données réelles des
trois sports en local, 107 verts + 1 avertissement attendu) :

* dbt : `not_null`, `unique`, `relationships`, `accepted_values`, tests génériques maison
  (`unique_combination`, `value_between`, `volume_check`), tests singuliers (taux de
  rejet, cohérence du mart transversal avec chaque sport, valeur de `matchs_par_entite`),
  fraîcheur des sources ;
* ingestion : idempotence (recharger ne duplique aucune ligne brute, comptées avant et après),
  tests unitaires sans réseau ;
* DAG : import des 4 DAG avec Airflow 2.11.0 installé (`scripts/check_dags.py`), sans
  exécution des tâches ;
* CI : ruff, compilation, `docker compose config`, import des DAG, `dbt build` sur
  PostgreSQL de service (les workflows n'ont pas encore tourné sur GitHub).

**Non testé** : l'exécution réelle d'Airflow (webserver, scheduler, déclenchement des DAG)
et le `docker compose up` complet (construction des images comprise) n'ont pas été lancés
sur le serveur de développement (mémoire insuffisante, Docker indisponible). Les commandes
que les DAG appellent (ingestion, dbt) ont été exécutées pour de vrai contre PostgreSQL.
Premier essai complet à faire sur Docker Desktop.

Avertissement connu : sur les données réelles, 24 lignes de statistiques de tennis n'ont
pas de match correspondant dans la source (test `relationships` en avertissement, pas en erreur).

## Licence

Code : [MIT](LICENSE). Données : licences des sources, non redistribuées ([NOTICE.md](NOTICE.md)).

---

## English

A complete, reproducible data pipeline on three open sports datasets (tennis, American
football, baseball): **Airflow** (orchestration), **PostgreSQL 16** (warehouse),
**dbt Core** (transformation and tests), started with Docker Compose.

> **Goal: to show how I handle data** (ingestion, modelling, quality, orchestration, CI).
> It is not a product and nothing is sold. **No data is redistributed**: this repository
> holds code only. Each source is downloaded at run time, on your machine, under its own
> licence (see the table and [NOTICE.md](NOTICE.md)). The tennis source is non-commercial
> and share-alike, so this is a non-commercial showcase.

### Architecture

Same diagram as in the French section above. Sources (tennis, NFL, baseball) are downloaded
politely (retries, honest User-Agent, one second between calls) into `raw_<sport>` tables
(everything as text, idempotent loads). Airflow runs one DAG per sport (`download`,
`load_raw`, `dbt_source_freshness`, `dbt_build`; 3 retries, so 4 attempts, exponential
backoff) and a master DAG `sports_master_daily` (05:00) that triggers the three sport DAGs
(in parallel while the scheduler has free slots; Airflow parallelism is 8), then builds the
cross-sport mart only if all three succeeded.

dbt freshness is measured on the load time (`_loaded_at`): it proves the ingestion ran
recently, not that the source holds recent matches.

### Run it in 3 commands

Requires Docker Desktop (4 GB of free RAM recommended for Airflow).

```bash
cp .env.example .env              # LOCAL default passwords, change them if the machine is shared
docker compose up -d --build      # warehouse, Airflow metadata DB, webserver, scheduler
# then open http://127.0.0.1:8080 (admin / password from .env) and trigger sports_master_daily
```

Everything is bound to `127.0.0.1`. Warehouse: `psql -h 127.0.0.1 -p 5433 -U sports warehouse`.
Standalone dbt: `docker compose run --rm dbt build`.

#### Try it without Airflow, on synthetic data

`scripts/load_synthetic.sh` generates small invented datasets, loads them into a **separate**
database (`warehouse_synthetic`, created if needed: your real data is never overwritten) and
runs `dbt build`. It needs a PostgreSQL and the Python dependencies:

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
cp .env.example .env && docker compose up -d warehouse   # local PostgreSQL, port 5433
scripts/load_synthetic.sh                                # reads .env (host 127.0.0.1, port 5433)
```

### Sources and licences

Licences were read in the source repositories on 2026-12-23.

| Sport | Source | Licence | Attribution required |
|---|---|---|---|
| Tennis | [Match Charting Project](https://github.com/JeffSackmann/tennis_MatchChartingProject) (Jeff Sackmann, Tennis Abstract) | CC BY-NC-SA 4.0: non-commercial, share-alike | Yes: "The Tennis Abstract Match Charting Project" |
| American football | [nflverse-data](https://github.com/nflverse/nflverse-data) (`schedules`, `teams` releases) | CC BY 4.0 | Yes: "nflverse", changes indicated |
| Baseball | [Retrosheet](https://www.retrosheet.org/gamelogs/index.html) (game logs) | Free use if the Retrosheet notice is displayed | Yes: notice below |

> **Retrosheet notice**: The information used here was obtained free of charge from and is
> copyrighted by Retrosheet. Interested parties may contact Retrosheet at
> www.retrosheet.org.

`tennis_atp` returned 404 (replaced by the Match Charting Project), Lahman was not
automatable (replaced by Retrosheet), Formula 1 is not in v1. Details in [NOTICE.md](NOTICE.md).

### dbt layers

| Layer | Role | Folder |
|---|---|---|
| `raw_<sport>` | raw text, idempotent (`_source_file`, `_loaded_at`) | `ingestion/` |
| `staging` | typing, cleaning, audited rejected rows (malformed or duplicates) | `dbt/models/staging/` |
| `intermediate` | common grain "one match" for every sport | `dbt/models/intermediate/` |
| `marts` | 2 tables per sport + `mart_saisons_tous_sports` | `dbt/models/marts/` |

Naming: `stg_<sport>__<entity>`, `int_<topic>`, `mart_<sport>_<topic>`. One README per layer.

Scope of the cross-sport mart: NFL counts played games of all types (regular season and
playoffs), baseball counts regular-season game logs, tennis only counts the matches charted
by the Match Charting Project (a sample, not the whole tour). `matchs_par_entite` is the
average number of matches per player or team and season (about 162 in baseball).

### dbt documentation

Locally: `cd dbt && dbt docs generate && dbt docs serve`.

Online: the workflow `.github/workflows/docs.yml` publishes the dbt documentation (lineage
graph, models, tests) on GitHub Pages on every push to `main`. It is built on the
**synthetic datasets**: nothing is downloaded and no secret is used.
**One-time setup**: in the GitHub repository, `Settings > Pages > Source: GitHub Actions`.

### Tested / not tested

Tested: synthetic datasets locally (108 dbt nodes and tests green), real data for the three
sports locally (107 green + 1 expected warning), idempotent loads (raw row counts before and
after), unit tests, lint, import of the 4 DAGs with Airflow 2.11.0 installed (tasks not
executed). In CI (workflows not yet run on GitHub): compose validation, DAG import,
`dbt build` on a PostgreSQL service. **Not tested**: Airflow
running for real and a full `docker compose up` including the image builds (not run on the
development server: too little RAM, no Docker access). The commands the DAGs call were run
for real against PostgreSQL. Please do the first full run on Docker Desktop and report
anything odd.

### Layout

```
airflow/dags/   one DAG per sport + master DAG      ingestion/   one module per sport
dbt/            staging, intermediate, marts, tests  scripts/     synthetic load, DAG checks
docker/         Airflow and dbt images               .github/     CI and docs publishing
```
