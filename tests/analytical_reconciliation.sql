-- Compare fact rows in both directions, including all monetary values.
{% for entity in ['balance', 'transaction'] %}
select '{{ entity }}' as entity
where exists (
    (select * from {{ ref('stg_loan_' ~ entity) }} except all select * from {{ ref('fct_loan_' ~ entity) }})
    union all
    (select * from {{ ref('fct_loan_' ~ entity) }} except all select * from {{ ref('stg_loan_' ~ entity) }})
)
union all
{% endfor %}
select 'account' as entity
where exists (
    (select * from {{ ref('stg_loan_account') }} except all select * from {{ ref('dim_loan_account_identity') }})
    union all
    (select * from {{ ref('dim_loan_account_identity') }} except all select * from {{ ref('stg_loan_account') }})
)
