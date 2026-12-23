{#- Data quality budget: ages outside 12 to 60 years are source errors that staging sets to null.
    There must be very few (less than 0.05 % of the match sides), otherwise the source has degraded.
    The tiny synthetic data plants one such age, so its budget is 5 %. -#}
with counts as (
    select
        count(*) filter (where winner_age_raw is not null and winner_age is null)
        + count(*) filter (where loser_age_raw is not null and loser_age is null) as suspect,
        count(*) * 2 as sides
    from {{ ref('stg_tennis__tour_matches') }}
)
select suspect, sides
from counts
where sides > 0 and suspect::numeric / sides > {{ 0.0005 if var('volume_profile', 'real') == 'real' else 0.05 }}
