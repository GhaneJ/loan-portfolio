{{ config(materialized='view', schema='cleansed') }}

select
    cast({{ clean_text('LoanAccountBalanceId') }} as bigint) as loan_account_balance_id,
    cast({{ clean_text('SourceId') }} as bigint) as source_id,
    cast({{ clean_text('BalanceDateId') }} as bigint) as balance_date_id,
    cast({{ clean_text('LoanAccountId') }} as bigint) as loan_account_id,
    cast({{ clean_text('ProductId') }} as bigint) as product_id,
    cast({{ clean_text('AccountCurrencyId') }} as bigint) as account_currency_id,
    cast({{ clean_text('AccountStatusId') }} as bigint) as account_status_id,
    cast({{ clean_text('NumOfTransactions') }} as bigint) as num_of_transactions,
    {{ clean_numeric('NetTransactionAmount') }} as net_transaction_amount,
    {{ clean_numeric('NetTransactionAmountSek') }} as net_transaction_amount_sek,
    {{ clean_numeric('AccruedInterest') }} as accrued_interest,
    {{ clean_numeric('AccruedInterestSEK') }} as accrued_interest_sek,
    {{ clean_numeric('Balance') }} as balance,
    {{ clean_numeric('BalanceSek') }} as balance_sek,
    {{ clean_numeric('LTV') }} as ltv,
    cast({{ clean_text('PrecedingId') }} as bigint) as preceding_id
from {{ source('raw', 'loan_balance') }}
