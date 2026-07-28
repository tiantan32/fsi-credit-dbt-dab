-- Bronze: customer data (CSV) from internal KYC processes.
-- Daily ingestion from internal relational databases via a CDC pipeline.
{{ config(materialized = 'table') }}

select *
from read_files(
  '{{ var("raw_volume_path") }}/internalbanking/customer',
  format => 'csv',
  header => true,
  inferSchema => true,
  schemaHints => 'passport_expiry DATE, visa_expiry DATE, join_date DATE, dob DATE'
)
