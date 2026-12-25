-- One row per won deal and attribution model
with won_deals as (

    select
        *,
        row_number() over (partition by contact_id order by close_date, deal_id) as deal_rank
    from {{ ref('stg_deals') }}
    where deal_stage = 'closedwon'

)

select
    won_deals.deal_id,
    won_deals.contact_id,
    won_deals.close_date,
    won_deals.amount as revenue,
    case when won_deals.deal_rank = 1 then 1 else 0 end as is_new_customer,
    attribution.attribution_model,
    attribution.channel,
    attribution.campaign
from won_deals
inner join {{ ref('int_contact_attribution') }} as attribution
    on won_deals.contact_id = attribution.contact_id
