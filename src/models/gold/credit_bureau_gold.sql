-- Gold: cleaned credit bureau data.
-- Data-quality rule from the source pipeline (drop rows with null CUST_ID) is
-- expressed as a dbt test in schema.yml (not_null on cust_id); here we filter
-- to match the original @expect_or_drop("CUST_ID IS NOT NULL") behavior.
{{ config(materialized = 'table') }}

select *
from {{ ref('credit_bureau_bronze') }}
where CUST_ID is not null
