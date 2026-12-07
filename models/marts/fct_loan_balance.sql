{{ config(materialized='table', schema='analytics') }}

-- Preserve the source grain and the original signed monetary amounts.
select
    loan_account_balance_id,
    source_id,
    balance_date_id,
    loan_account_id,
    product_id,
    account_currency_id,
    account_status_id,
    num_of_transactions,
    net_transaction_amount,
    net_transaction_amount_sek,
    accrued_interest,
    accrued_interest_sek,
    balance,
    balance_sek,
    ltv,
    preceding_id
from {{ ref('stg_loan_balance') }}
