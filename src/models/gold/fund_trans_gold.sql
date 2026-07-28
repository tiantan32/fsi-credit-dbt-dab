-- Gold: per-customer fund-transfer behavioral features.
-- Computes sent (payer) and received (payee) transaction metrics over trailing
-- 3-, 6-, and 12-month windows relative to the most recent transaction date.
-- Provides payment-behavior signals for credit risk assessment.
{{ config(materialized = 'table') }}

with funds as (
  select *, to_date(datetime) as txn_date
  from {{ ref('fund_trans_silver') }}
),

max_dt as (
  select max(txn_date) as max_dt from funds
),

-- Payer (sent) aggregates per window
payer as (
  select
    f.payer_cust_id as cust_id,
    count(distinct case when f.txn_date >= add_months(m.max_dt, -3)  then f.payer_cust_id end) as dist_payer_cnt_3m,
    count(case when f.txn_date >= add_months(m.max_dt, -3)  then 1 end)                         as sent_txn_cnt_3m,
    sum(case when f.txn_date >= add_months(m.max_dt, -3)  then f.txn_amt end)                   as sent_txn_amt_3m,
    avg(case when f.txn_date >= add_months(m.max_dt, -3)  then f.txn_amt end)                   as sent_amt_avg_3m,
    count(distinct case when f.txn_date >= add_months(m.max_dt, -6)  then f.payer_cust_id end) as dist_payer_cnt_6m,
    count(case when f.txn_date >= add_months(m.max_dt, -6)  then 1 end)                         as sent_txn_cnt_6m,
    sum(case when f.txn_date >= add_months(m.max_dt, -6)  then f.txn_amt end)                   as sent_txn_amt_6m,
    avg(case when f.txn_date >= add_months(m.max_dt, -6)  then f.txn_amt end)                   as sent_amt_avg_6m,
    count(distinct case when f.txn_date >= add_months(m.max_dt, -12) then f.payer_cust_id end) as dist_payer_cnt_12m,
    count(case when f.txn_date >= add_months(m.max_dt, -12) then 1 end)                         as sent_txn_cnt_12m,
    sum(case when f.txn_date >= add_months(m.max_dt, -12) then f.txn_amt end)                   as sent_txn_amt_12m,
    avg(case when f.txn_date >= add_months(m.max_dt, -12) then f.txn_amt end)                   as sent_amt_avg_12m
  from funds f
  cross join max_dt m
  group by f.payer_cust_id
),

-- Payee (received) aggregates per window
payee as (
  select
    f.payee_cust_id as cust_id,
    count(distinct case when f.txn_date >= add_months(m.max_dt, -3)  then f.payee_cust_id end) as dist_payee_cnt_3m,
    count(case when f.txn_date >= add_months(m.max_dt, -3)  then 1 end)                         as rcvd_txn_cnt_3m,
    sum(case when f.txn_date >= add_months(m.max_dt, -3)  then f.txn_amt end)                   as rcvd_txn_amt_3m,
    avg(case when f.txn_date >= add_months(m.max_dt, -3)  then f.txn_amt end)                   as rcvd_amt_avg_3m,
    count(distinct case when f.txn_date >= add_months(m.max_dt, -6)  then f.payee_cust_id end) as dist_payee_cnt_6m,
    count(case when f.txn_date >= add_months(m.max_dt, -6)  then 1 end)                         as rcvd_txn_cnt_6m,
    sum(case when f.txn_date >= add_months(m.max_dt, -6)  then f.txn_amt end)                   as rcvd_txn_amt_6m,
    avg(case when f.txn_date >= add_months(m.max_dt, -6)  then f.txn_amt end)                   as rcvd_amt_avg_6m,
    count(distinct case when f.txn_date >= add_months(m.max_dt, -12) then f.payee_cust_id end) as dist_payee_cnt_12m,
    count(case when f.txn_date >= add_months(m.max_dt, -12) then 1 end)                         as rcvd_txn_cnt_12m,
    sum(case when f.txn_date >= add_months(m.max_dt, -12) then f.txn_amt end)                   as rcvd_txn_amt_12m,
    avg(case when f.txn_date >= add_months(m.max_dt, -12) then f.txn_amt end)                   as rcvd_amt_avg_12m
  from funds f
  cross join max_dt m
  group by f.payee_cust_id
)

select
  c.cust_id,
  payer.* except (cust_id),
  payee.* except (cust_id)
from {{ ref('customer_silver') }} as c
left join payer on c.cust_id = payer.cust_id
left join payee on c.cust_id = payee.cust_id
