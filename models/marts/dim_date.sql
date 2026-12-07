{{ config(materialized='table', schema='analytics') }}

with source_dates as (
    {% for c in ['open_date','cancelled_date','value_date','maturity_date','next_invoice_date','calculated_maturity_date'] %}
    select {{ c }} as full_date from {{ ref('stg_loan_account') }}
    union all
    {% endfor %}
    select to_date(balance_date_id::text, 'YYYYMMDD') from {{ ref('stg_loan_balance') }}
    {% for c in ['transaction_date_id','value_date_id','entry_date_id'] %}
    union all
    select to_date({{ c }}::text, 'YYYYMMDD') from {{ ref('stg_loan_transaction') }}
    {% endfor %}
), bounds as (
    select date_trunc('year', min(full_date))::date as first_date,
           (date_trunc('year', max(full_date)) + interval '1 year - 1 day')::date as last_date
    from source_dates
), calendar as (
    select d::date as full_date
    from bounds
    cross join lateral generate_series(first_date::timestamp, last_date::timestamp, interval '1 day') as dates(d)
)
select
    to_char(full_date, 'YYYYMMDD')::bigint as date_key,
    full_date,
    extract(year from full_date)::integer as year,
    extract(quarter from full_date)::integer as quarter,
    extract(month from full_date)::integer as month,
    to_char(full_date, 'FMMonth') as month_name,
    to_char(full_date, 'YYYY-MM') as year_month,
    extract(day from full_date)::integer as day,
    extract(isodow from full_date)::integer as day_of_week
from calendar
