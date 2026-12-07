-- Each cleansed model must preserve its source row count.
{% for entity in ['account', 'balance', 'transaction'] %}
select '{{ entity }}' as entity
where (select count(*) from {{ ref('stg_loan_' ~ entity) }})
   <> (select count(*) from {{ source('raw', 'loan_' ~ entity) }})
{% if not loop.last %} union all {% endif %}
{% endfor %}
