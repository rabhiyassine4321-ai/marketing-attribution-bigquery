-- Two rows per contact: one for each attribution model.
-- A touch counts only if it matches a campaign that really exists in the ad platforms.
with campaigns as (

    select distinct channel, campaign from {{ ref('stg_ad_spend') }}

),

touches as (

    select contact_id, created_date, 'first_touch' as attribution_model,
           first_channel as channel, first_campaign as campaign
    from {{ ref('stg_contacts') }}

    union all

    select contact_id, created_date, 'last_touch' as attribution_model,
           last_channel as channel, last_campaign as campaign
    from {{ ref('stg_contacts') }}

)

select
    touches.contact_id,
    touches.created_date,
    touches.attribution_model,
    coalesce(campaigns.channel, 'unattributed') as channel,
    coalesce(campaigns.campaign, 'unattributed') as campaign
from touches
left join campaigns
    on touches.channel = campaigns.channel
    and touches.campaign = campaigns.campaign
