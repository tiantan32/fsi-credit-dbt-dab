-- Silver: customer profile enriched with relationship attributes.
-- Joins KYC customer records to relationship data and derives birth_year.
-- The `id` column on customer is the customer key (relationship.cust_id).
{{ config(materialized = 'view') }}

select
  customer.* except (dob, _rescued_data),
  -- keep relationship.cust_id: it is the customer key used by the gold models
  relationship.* except (_rescued_data, id, operation),
  year(customer.dob) as birth_year
from {{ ref('customer_bronze') }} as customer
left join {{ ref('relationship_bronze') }} as relationship
  on customer.id = relationship.cust_id
