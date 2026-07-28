-- Silver: fund transfers enriched with payer/payee customer IDs.
-- Joins each transfer's payer and payee accounts back to their customers.
{{ config(materialized = 'view') }}

select
  payer_account.cust_id as payer_cust_id,
  payee_account.cust_id as payee_cust_id,
  fund.*
from {{ ref('fund_trans_bronze') }} as fund
left join {{ ref('account_bronze') }} as payer_account
  on fund.payer_acc_id = payer_account.id
left join {{ ref('account_bronze') }} as payee_account
  on fund.payee_acc_id = payee_account.id
