{{ config(materialized='table', schema='analytics') }}

-- A stable account identifier connects both facts to current account attributes.
select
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
    calculated_maturity_date
from {{ ref('dim_loan_account') }}
where is_current
