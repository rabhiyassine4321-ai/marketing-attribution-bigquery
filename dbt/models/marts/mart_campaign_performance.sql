-- Final table for the dashboard: one row per month, attribution model and campaign.
-- Spend is counted on the day of the ad, leads when created, revenue when the deal closes.
with events as (

    select
        spend_date as event_date, models.attribution_model, channel, campaign,
        spend, clicks, 0 as leads, 0 as new_customers, 0 as revenue
    from {{ ref('stg_ad_spend') }}
    cross join (
        select 'first_touch' as attribution_model
        union all
        select 'last_touch' as attribution_model
    ) as models

    union all

    select created_date, attribution_model, channel, campaign, 0, 0, 1, 0, 0
    from {{ ref('int_contact_attribution') }}

    union all

    select close_date, attribution_model, channel, campaign, 0, 0, 0, is_new_customer, revenue
    from {{ ref('fct_won_deals') }}

),

monthly as (

    select
        cast({{ dbt.date_trunc('month', 'event_date') }} as date) as month,
        attribution_model,
        channel,
        campaign,
        sum(spend) as spend,
        sum(clicks) as clicks,
        sum(leads) as leads,
        sum(new_customers) as new_customers,
        sum(revenue) as revenue
    from events
    group by 1, 2, 3, 4

)

select
    *,
    -- NULL when there was no customer or no spend, instead of a division error
    case when spend > 0 then round(spend / nullif(new_customers, 0), 2) end as cac,
    round(revenue / nullif(spend, 0), 2) as roas
from monthly
