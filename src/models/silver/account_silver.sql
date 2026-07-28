-- Silver: per-customer account summary.
-- Aggregates account count and average balance, plus the customer's USD account
-- balances. Provides the financial summary used for credit decisioning.
{{ config(materialized = 'view') }}

with cust_acc as (
  select
    cust_id,
    count(1)      as num_accs,
    avg(balance)  as avg_balance
  from {{ ref('account_bronze') }}
  group by cust_id
),

acc_usd as (
  select
    cust_id,
    balance            as balance_usd,
    available_balance  as available_balance_usd,
    operation
  from {{ ref('account_bronze') }}
  where currency = 'USD'
)

select
  cust_acc.cust_id,
  cust_acc.num_accs,
  cust_acc.avg_balance,
  acc_usd.balance_usd,
  acc_usd.available_balance_usd,
  acc_usd.operation
from cust_acc
left join acc_usd
  on cust_acc.cust_id = acc_usd.cust_id
