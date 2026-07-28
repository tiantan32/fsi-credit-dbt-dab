-- Gold: telco partner data enriched with the internal customer id.
-- Joins telco records to customers on phone number. Alternative data source
-- used to evaluate creditworthiness.
{{ config(materialized = 'table') }}

select
  customer.id as cust_id,
  telco.*
from {{ ref('telco_bronze') }} as telco
left join {{ ref('customer_bronze') }} as customer
  on telco.user_phone = customer.mobile_phone
