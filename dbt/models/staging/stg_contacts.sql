-- One row per contact, with clean first and last advertising touches
select distinct
    contact_id,
    cast(created_date as date) as created_date,
    {{ clean_channel('first_utm_source') }} as first_channel,
    {{ clean_campaign('first_utm_campaign') }} as first_campaign,
    {{ clean_channel('last_utm_source') }} as last_channel,
    {{ clean_campaign('last_utm_campaign') }} as last_campaign
from {{ source('raw_marketing', 'hubspot_contacts') }}
