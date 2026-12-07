select loan_account_id
from {{ ref('stg_loan_account') }}
where open_date_id is distinct from to_char(open_date, 'YYYYMMDD')::bigint
   or cancelled_date_id is distinct from to_char(cancelled_date, 'YYYYMMDD')::bigint
