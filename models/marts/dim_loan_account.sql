{{ config(materialized='table', schema='analytics') }}

-- Snapshot timestamps describe observed changes, not historical business dates.
select
    dbt_scd_id as loan_account_key,
    loan_account_id,
    source_id,
    account_number,
    iban,
    bban,
    account_currency_id,
    account_currency,
    organization_id,
    organization_name,
    channel_id,
    broker_id,
    open_date_id,
    open_date,
    cancelled_date_id,
    cancelled_date,
    value_date,
    maturity_date,
    product_id,
    product,
    invoice_day,
    current_installment_amount,
    current_invoice_fee,
    repayment_rate,
    next_invoice_date,
    calculated_maturity_date,
    dbt_valid_from as valid_from,
    dbt_valid_to as valid_to,
    dbt_valid_to is null as is_current
from {{ ref('loan_account_snapshot') }}
