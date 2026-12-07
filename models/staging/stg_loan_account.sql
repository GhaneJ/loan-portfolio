{{ config(materialized='view', schema='cleansed') }}

select
    cast({{ clean_text('LoanAccountId') }} as bigint) as loan_account_id,
    cast({{ clean_text('SourceId') }} as bigint) as source_id,
    {{ clean_text('AccountNumber') }} as account_number,
    {{ clean_text('IBAN') }} as iban,
    {{ clean_text('BBAN') }} as bban,
    cast({{ clean_text('AccountCurrencyId') }} as bigint) as account_currency_id,
    {{ clean_text('AccountCurrency') }} as account_currency,
    cast({{ clean_text('OrganizationId') }} as bigint) as organization_id,
    {{ clean_text('OrganizationName') }} as organization_name,
    cast({{ clean_text('ChannelID') }} as bigint) as channel_id,
    cast({{ clean_text('BrokerId') }} as bigint) as broker_id,
    cast({{ clean_text('OpenDateId') }} as bigint) as open_date_id,
    cast({{ clean_text('OpenDate') }} as date) as open_date,
    cast(nullif({{ clean_text('CancelledDateId') }}, '-1') as bigint) as cancelled_date_id,
    cast({{ clean_text('CancelledDate') }} as date) as cancelled_date,
    cast({{ clean_text('ValueDate') }} as date) as value_date,
    cast({{ clean_text('MaturityDate') }} as date) as maturity_date,
    cast({{ clean_text('ProductId') }} as bigint) as product_id,
    {{ clean_text('Product') }} as product,
    cast({{ clean_text('InvoiceDay') }} as bigint) as invoice_day,
    {{ clean_numeric('CurrentInstallmentAmount') }} as current_installment_amount,
    {{ clean_numeric('CurrentInvoiceFee') }} as current_invoice_fee,
    {{ clean_numeric('RepaymentRate') }} as repayment_rate,
    cast({{ clean_text('NextInvoiceDate') }} as date) as next_invoice_date,
    cast({{ clean_text('CalculatedMaturityDate') }} as date) as calculated_maturity_date
from {{ source('raw', 'loan_account') }}
