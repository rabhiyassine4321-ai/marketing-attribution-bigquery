-- One row per day and campaign, both ad platforms together
with all_platforms as (

    select distinct  -- removes rows exported twice
        cast(date as date) as spend_date,
        'google' as channel,
        {{ clean_campaign('campaign_name') }} as campaign,
        cast(impressions as {{ dbt.type_int() }}) as impressions,
        cast(clicks as {{ dbt.type_int() }}) as clicks,
        cast(cost_micros as {{ dbt.type_numeric() }}) / 1000000 as spend
    from {{ source('raw_marketing', 'google_ads') }}

    union all

    select distinct
        cast(date_start as date) as spend_date,
        'meta' as channel,
        {{ clean_campaign('campaign_name') }} as campaign,
        cast(impressions as {{ dbt.type_int() }}) as impressions,
        cast(clicks as {{ dbt.type_int() }}) as clicks,
        cast(spend as {{ dbt.type_numeric() }}) as spend
    from {{ source('raw_marketing', 'meta_ads') }}

)

select * from all_platforms
