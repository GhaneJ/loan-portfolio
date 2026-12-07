select loan_account_id, balance_date_id
from {{ ref('stg_loan_balance') }}
group by loan_account_id, balance_date_id
having count(*) > 1
