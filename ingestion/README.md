# ingestion

One module per sport (`tennis.py`, `nfl.py`, `baseball.py`), shared helpers in `common.py`.

```bash
python -m ingestion.run all tennis            # download then load one sport
python -m ingestion.run download nfl baseball # download only
python -m ingestion.run load                  # load every sport already in $DATA_DIR
python -m ingestion.synthetic out/            # tiny synthetic files, same formats (no network)
python -m ingestion.run load --data-dir out/
```

* **Polite**: honest `User-Agent`, retries with backoff (respects `Retry-After`), one second
  between downloads.
* **Raw**: every column is loaded as text into `raw_<sport>.<table>` with `_source_file` and
  `_loaded_at`. Typing is dbt's job.
* **Idempotent**: loading a file deletes its previous rows and inserts the new ones in a single
  transaction. Running twice leaves the same row count. New source columns are added, never dropped.
* Settings come from `WAREHOUSE_*` and `DATA_DIR` environment variables, never from code.
* Downloaded files go to `data/` (git-ignored, never committed).
