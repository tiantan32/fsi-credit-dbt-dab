-- Bronze: relationship data (CSV). Represents the bank-to-customer relationship.
-- Source: internal banking databases.
{{ config(materialized = 'table') }}

select *
from read_files(
  '{{ var("raw_volume_path") }}/internalbanking/relationship',
  format => 'csv',
  header => true,
  inferSchema => true
)
