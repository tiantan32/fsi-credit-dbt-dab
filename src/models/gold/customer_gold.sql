-- Gold: comprehensive customer profile.
-- System of record joining the silver customer profile to account aggregations.
{{ config(materialized = 'table') }}

select
  customer.*,
  account.avg_balance,
  account.num_accs,
  account.balance_usd,
  account.available_balance_usd
from {{ ref('customer_silver') }} as customer
left join {{ ref('account_silver') }} as account
  on customer.cust_id = account.cust_id

-- ci: end-to-end pipeline verification
