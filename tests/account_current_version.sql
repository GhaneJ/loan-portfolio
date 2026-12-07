-- Every source account must have exactly one current version.
with current_versions as (
    select loan_account_id, count(*) as version_count
    from {{ ref('dim_loan_account') }}
    where is_current
    group by loan_account_id
)
select coalesce(s.loan_account_id, v.loan_account_id) as loan_account_id
from {{ ref('stg_loan_account') }} s
full join current_versions v using (loan_account_id)
where s.loan_account_id is null or v.version_count is distinct from 1::bigint
