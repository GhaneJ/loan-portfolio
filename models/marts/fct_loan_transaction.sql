{{ config(materialized='table', schema='analytics') }}

-- Preserve the source grain and the original signed monetary amounts.
select
    loan_account_transaction_id,
    source_id,
    transaction_date_id,
    value_date_id,
    entry_date_id,
    loan_account_id,
    transaction_type_id,
    transaction_status,
    rectify_status,
    transaction_currency_id,
    transaction_amount,
    transaction_amount_sek,
    counterpart_clearing_number,
    counterpart_bic,
    counterpart_iban,
    transaction_reference,
    exchange_rate_id,
    transaction_text,
    account_servicer_reference,
    counterpart_id,
    counterpart_account_number,
    counterpart_bank_name,
    transaction_date_time,
    is_direct_debit,
    gl_account,
    event_name,
    invoice_id
from {{ ref('stg_loan_transaction') }}
