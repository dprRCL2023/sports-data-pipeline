# staging

One sub-folder per sport. Each model reads one raw table (declared in `_<sport>__sources.yml`,
with a freshness test) and does only: typing, trimming, renaming, deduplication.

* Tennis: malformed or duplicated source lines go to `stg_tennis__matches_rejected` (audited,
  reject rate tested), valid ones to `stg_tennis__matches` (key `match_id`).
* NFL: games not yet played have no score, flagged by `is_played`.
* Baseball: Retrosheet game logs have no header; the ingestion names the first 21 columns.

No business aggregation here: that belongs to marts.
