-- Bronze: fund transfer data (JSON). Real-time payment transactions,
-- originally streamed through Kafka.
{{ config(materialized = 'table') }}

select *
from read_files(
  '{{ var("raw_volume_path") }}/fund_trans',
  format => 'json'
)
