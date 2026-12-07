{% snapshot loan_account_snapshot %}

{{ config(target_schema='snapshots', unique_key='loan_account_id',
          strategy='check', check_cols='all') }}

select *
from {{ ref('stg_loan_account') }}

{% endsnapshot %}
