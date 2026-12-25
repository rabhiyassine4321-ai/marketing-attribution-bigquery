-- For each attribution model, total revenue must equal the CRM total
with crm as (
    select sum(amount) as revenue from {{ ref('stg_deals') }} where deal_stage = 'closedwon'
),
mart as (
    select attribution_model, sum(revenue) as revenue
    from {{ ref('mart_campaign_performance') }}
    group by attribution_model
)
select mart.* from mart cross join crm
where abs(mart.revenue - crm.revenue) > 0.01
