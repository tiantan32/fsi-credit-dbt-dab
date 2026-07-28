-- Bronze: telco partner data (JSON). External alternative-data source,
-- ingested weekly to augment internal banking data for creditworthiness.
{{ config(materialized = 'table') }}

select *
from read_files(
  '{{ var("raw_volume_path") }}/telco',
  format => 'json'
)
