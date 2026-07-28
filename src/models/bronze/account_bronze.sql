-- Bronze: account data (CSV) from internal banking systems.
-- Daily ingestion via a CDC pipeline.
{{ config(materialized = 'table') }}

select *
from read_files(
  '{{ var("raw_volume_path") }}/internalbanking/account',
  format => 'csv',
  header => true,
  inferSchema => true
)
