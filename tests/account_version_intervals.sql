-- Validity periods must be ordered and must not overlap.
with versions as (
    select *, lead(valid_from) over (
        partition by loan_account_id order by valid_from, loan_account_key
    ) as next_valid_from
    from {{ ref('dim_loan_account') }}
)
select loan_account_key
from versions
where (valid_to is not null and valid_to <= valid_from)
   or (next_valid_from is not null and (valid_to is null or valid_to > next_valid_from))
