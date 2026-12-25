-- One row per deal: only its most recent version
with ranked as (

    select
        deal_id,
        contact_id,
        deal_stage,
        cast(amount as {{ dbt.type_numeric() }}) as amount,
        cast({{ empty_to_null('close_date') }} as date) as close_date,
        row_number() over (
            partition by deal_id
            order by cast(updated_at as {{ dbt.type_timestamp() }}) desc
        ) as version_rank
    from {{ source('raw_marketing', 'hubspot_deals') }}

)

select deal_id, contact_id, deal_stage, amount, close_date
from ranked
where version_rank = 1
