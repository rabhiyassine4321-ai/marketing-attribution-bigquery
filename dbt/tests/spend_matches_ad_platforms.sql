-- For each attribution model, total spend must equal the ad platforms total
with platforms as (
    select sum(spend) as spend from {{ ref('stg_ad_spend') }}
),
mart as (
    select attribution_model, sum(spend) as spend
    from {{ ref('mart_campaign_performance') }}
    group by attribution_model
)
select mart.* from mart cross join platforms
where abs(mart.spend - platforms.spend) > 0.01
