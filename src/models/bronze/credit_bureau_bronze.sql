-- Bronze: credit bureau data (JSON). Customer credit history / creditworthiness,
-- accessed monthly via API from government agencies or central banks.
{{ config(materialized = 'table') }}

select *
from read_files(
  '{{ var("raw_volume_path") }}/credit_bureau',
  format => 'json'
)
