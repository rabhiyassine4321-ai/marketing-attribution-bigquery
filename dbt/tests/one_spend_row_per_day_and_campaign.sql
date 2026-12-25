-- Finds spend counted twice
select spend_date, channel, campaign, count(*) as row_count
from {{ ref('stg_ad_spend') }}
group by spend_date, channel, campaign
having count(*) > 1
