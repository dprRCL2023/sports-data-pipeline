# sports-data-pipeline

**FR** | [EN](#english)

Pipeline de données complet et reproductible sur trois sports ouverts (tennis,
football américain, baseball) : **Airflow** (orchestration), **PostgreSQL 16**
(entrepôt), **dbt Core** (transformation et tests), le tout lancé par Docker Compose.

> **Objectif : montrer comment je gère des données** (ingestion, modélisation,
> qualité, orchestration, CI). Ce n'est pas un produit et rien n'est vendu.
> **Les données ne sont pas redistribuées** : ce dépôt ne contient que du code. Chaque
> source est téléchargée à l'exécution, sur votre machine, sous sa propre licence
> (voir le tableau et [NOTICE.md](NOTICE.md)). Deux sources sont non commerciales ou
> à partage identique : ce projet est une vitrine non commerciale.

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
(3 essais, délai exponentiel). Le DAG maître lance les trois en parallèle, puis le
mart transversal `mart_saisons_tous_sports` (seulement si les trois ont réussi).

## Lancement en 3 commandes

Prérequis : Docker Desktop (4 Go de RAM libres conseillés pour Airflow).

```bash
cp .env.example .env              # mots de passe LOCAUX par défaut, à changer si besoin
docker compose up -d --build      # entrepôt, métadonnées Airflow, webserver, scheduler
# puis ouvrir http://127.0.0.1:8080 (admin / mot de passe de .env) et déclencher sports_master_daily
```

Tout est lié à `127.0.0.1` (rien n'est exposé sur le réseau). Entrepôt :
`psql -h 127.0.0.1 -p 5433 -U sports warehouse`. dbt seul : `docker compose run --rm dbt build`.
Essai sans Airflow : `scripts/load_synthetic.sh` (jeux synthétiques, voir plus bas).

## Sources, licences, attribution

Licences relues dans les dépôts des sources le 2026-12-23.

| Sport | Source | Licence | Attribution obligatoire |
|---|---|---|---|
| Tennis | [Match Charting Project](https://github.com/JeffSackmann/tennis_MatchChartingProject) (Jeff Sackmann, Tennis Abstract) | CC BY-NC-SA 4.0 : non commercial, partage à l'identique | Oui : "The Tennis Abstract Match Charting Project" |
| Football américain | [nflverse-data](https://github.com/nflverse/nflverse-data) (releases `schedules`, `teams`) | CC BY 4.0 | Oui : "nflverse", modifications signalées |
| Baseball | [Retrosheet](https://www.retrosheet.org/gamelogs/index.html) (game logs) | Usage libre si l'avis Retrosheet est affiché | Oui : voir [NOTICE.md](NOTICE.md) |

Remplacements décidés à la vérification : `JeffSackmann/tennis_atp` répond 404, remplacé par
le Match Charting Project du même auteur ; Lahman (miroir GitHub 404, téléchargement
officiel par navigateur) remplacé par Retrosheet. Formule 1 (Jolpica) : non incluse en v1.
Chaque source est appelée poliment (pause d'une seconde, User-Agent explicite, retries
avec respect de `Retry-After`).

## Couches dbt

| Couche | Rôle | Dossier |
|---|---|---|
| `raw_<sport>` | texte brut, idempotent (`_source_file`, `_loaded_at`) | `ingestion/` |
| `staging` | typage, nettoyage, lignes rejetées auditées | `dbt/models/staging/` |
| `intermediate` | grain commun "un match" pour tous les sports | `dbt/models/intermediate/` |
| `marts` | 2 tables par sport + `mart_saisons_tous_sports` | `dbt/models/marts/` |

Nommage : `stg_<sport>__<entité>`, `int_<sujet>`, `mart_<sport>_<sujet>`. Un README par couche.
Documentation : `cd dbt && dbt docs generate && dbt docs serve`.

## Ce qui est testé, et ce qui ne l'est pas

Testé (jeux synthétiques en CI et en local, 107 modèles et tests dbt verts ; données
réelles des trois sports en local, 106 verts + 1 avertissement attendu) :

* dbt : `not_null`, `unique`, `relationships`, `accepted_values`, tests génériques maison
  (`unique_combination`, `value_between`, `volume_check`), tests singuliers (taux de
  rejet, cohérence du mart transversal avec chaque sport), fraîcheur des sources ;
* ingestion : idempotence (recharger ne duplique rien), tests unitaires sans réseau ;
* CI : ruff, compilation, `docker compose config`, import des DAG avec Airflow installé
  dans le job, `dbt build` sur PostgreSQL de service.

**Non testé** : l'exécution réelle d'Airflow (webserver, scheduler, déclenchement des DAG)
et le `docker compose up` complet n'ont pas été lancés sur le serveur de développement
(mémoire insuffisante, Docker indisponible). Les DAG sont vérifiés par import et par
structure en CI ; les commandes qu'ils appellent (ingestion, dbt) ont été exécutées pour de
vrai contre PostgreSQL. Premier essai complet à faire sur Docker Desktop.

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
> licence (see the table and [NOTICE.md](NOTICE.md)). Two sources are non-commercial or
> share-alike, so this is a non-commercial showcase.

### Run it in 3 commands

Requires Docker Desktop (4 GB of free RAM recommended for Airflow).

```bash
cp .env.example .env              # LOCAL default passwords, change them if the machine is shared
docker compose up -d --build      # warehouse, Airflow metadata DB, webserver, scheduler
# then open http://127.0.0.1:8080 (admin / password from .env) and trigger sports_master_daily
```

Everything is bound to `127.0.0.1`. Warehouse: `psql -h 127.0.0.1 -p 5433 -U sports warehouse`.
Standalone dbt: `docker compose run --rm dbt build`. Try without Airflow: `scripts/load_synthetic.sh`.

### Sources and licences

See the table above (same content): tennis CC BY-NC-SA 4.0 (non-commercial, share-alike),
nflverse CC BY 4.0, Retrosheet free use with its notice displayed. Licences were read in the
source repositories on 2026-12-23. `tennis_atp` returned 404 (replaced by the Match Charting
Project), Lahman was not automatable (replaced by Retrosheet), Formula 1 is not in v1.

### Tested / not tested

Tested: synthetic datasets in CI and locally (107 dbt nodes and tests green), real data for
the three sports locally (106 green + 1 expected warning), idempotent loads, lint, compose
validation, DAG import in CI. **Not tested**: Airflow running for real and a full
`docker compose up` (not run on the development server: too little RAM, no Docker access).
The commands the DAGs call were run for real against PostgreSQL. Please do the first full
run on Docker Desktop and report anything odd.

### Layout

```
airflow/dags/   one DAG per sport + master DAG      ingestion/   one module per sport
dbt/            staging, intermediate, marts, tests  scripts/     synthetic load, DAG checks
docker/         Airflow and dbt images               .github/     CI
```
