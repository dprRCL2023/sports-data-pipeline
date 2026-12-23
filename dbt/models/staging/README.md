# staging

One sub-folder per sport. Each model reads one raw table (declared in `_<sport>__sources.yml`,
with a freshness test) and does only: typing, trimming, renaming, deduplication.

* Tennis: malformed source lines and repeated `match_id` go to `stg_tennis__matches_rejected`
  (column `reject_reason`, audited, reject rate tested), the others to `stg_tennis__matches`
  (key `match_id`). Between two copies of a match the first by load time, file name, then a
  hash of the row is kept, so the choice is stable.
* NFL: games not yet played have no score, flagged by `is_played`.
* Baseball: Retrosheet game logs have no header; the ingestion names the first 21 columns.

No business aggregation here: that belongs to marts.
