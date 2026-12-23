# dbt project `sports_pipeline`

dbt Core with the `postgres` adapter (versions pinned in `requirements-dbt.txt`).

```bash
cd dbt
export WAREHOUSE_PASSWORD=...        # see ../.env.example; the profile reads WAREHOUSE_* only
dbt build                             # everything: models and tests
dbt build --select tag:tennis         # one sport (tags: tennis, nfl, baseball, cross_sport)
dbt source freshness                  # freshness of the raw tables
dbt build --vars '{volume_profile: synthetic}'   # thresholds for the tiny synthetic data
dbt docs generate && dbt docs serve   # documentation and lineage graph
```

## Layers

| Layer | Folder | Materialisation | Schema |
|---|---|---|---|
| sources | `models/staging/<sport>/_<sport>__sources.yml` | raw tables | `raw_<sport>` |
| staging | `models/staging/` | view | `staging` |
| intermediate | `models/intermediate/` | view | `intermediate` |
| marts | `models/marts/` | table | `marts` |

## Naming convention

* `base_<sport>__<entity>`: helper used only inside staging.
* `stg_<sport>__<entity>`: one source entity, typed and cleaned, one row per natural key.
* `int_<subject>`: shared logic between sports.
* `mart_<sport>_<subject>` and `mart_<subject>_tous_sports`: consumer tables.
* Columns: English snake_case in staging; mart names are French where they describe business
  concepts. Keys are `<entity>_id` or `<entity>_key`.

## Tests

* Built-in: `not_null`, `unique`, `relationships`, `accepted_values`.
* Custom generic tests (`tests/generic/`): `unique_combination`, `value_between`,
  `volume_check` (row count, with a real and a synthetic threshold).
* Singular tests (`tests/singular/`): tennis reject rate, cross-sport mart consistent with each
  sport, all three sports present.
* `flags.indirect_selection: cautious`: a test runs only when all the models it covers are
  selected, so per-sport builds stay green. The master DAG selects cross-sport tests eagerly.
