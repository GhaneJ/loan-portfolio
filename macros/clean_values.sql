{% macro clean_text(column_name) -%}
    nullif(nullif(btrim({{ adapter.quote(column_name) }}), 'NULL'), '')
{%- endmacro %}

{% macro clean_numeric(column_name) -%}
    cast(replace({{ clean_text(column_name) }}, ',', '.') as numeric)
{%- endmacro %}
