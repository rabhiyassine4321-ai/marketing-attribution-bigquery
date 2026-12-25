{# Empty text becomes NULL #}
{% macro empty_to_null(column) -%}
    nullif(trim({{ column }}), '')
{%- endmacro %}

{# 'Winter-Sale', ' winter sale' and 'Winter_Sale' all become 'winter_sale' #}
{% macro clean_campaign(column) -%}
    lower(replace(replace({{ empty_to_null(column) }}, '-', '_'), ' ', '_'))
{%- endmacro %}

{% macro clean_channel(column) -%}
    case
        when lower(trim({{ column }})) = 'google' then 'google'
        when lower(trim({{ column }})) in ('meta', 'facebook', 'fb', 'instagram') then 'meta'
    end
{%- endmacro %}
