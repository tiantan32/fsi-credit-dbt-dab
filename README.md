# fsi_credit_dbt

A Declarative Automation Bundle (DAB) that runs an FSI credit-decisioning
medallion pipeline with **dbt-core**. The layout follows the Databricks CLI
[`dbt-sql` template](https://github.com/databricks/cli/tree/main/libs/template/templates/dbt-sql):
dbt handles the transformations, and the bundle deploys a Databricks Job that
runs `dbt build` in production.

The dataset and bronze/silver/gold logic are ported from the
`fsi-credit-decisioning` demo (originally a Spark Declarative Pipeline) into dbt SQL.

## What it builds

Raw source files (credit bureau, internal banking customer/account/relationship,
fund transfers, telco) are staged into a Unity Catalog volume, then dbt builds:

| Layer  | Models |
|--------|--------|
| bronze | `credit_bureau_bronze`, `customer_bronze`, `relationship_bronze`, `account_bronze`, `fund_trans_bronze`, `telco_bronze` (tables via `read_files`) |
| silver | `fund_trans_silver`, `customer_silver`, `account_silver` (views) |
| gold   | `credit_bureau_gold`, `fund_trans_gold`, `telco_gold`, `customer_gold` (tables) |

`fund_trans_gold` produces the per-customer 3/6/12-month transaction features
used for credit risk scoring.

## Project structure

```
databricks.yml                # bundle definition + targets (dev/staging/prod)
dbt_project.yml               # dbt project config (paths, materializations, vars)
dbt_profiles/profiles.yml     # dbt profile used by the deployed job
requirements-dev.txt          # local dbt dependency
resources/
  fsi_credit_dbt.job.yml      # Job: stage raw data -> dbt build
src/
  _resources/00-setup.py      # notebook that stages raw data into the UC volume
  config.py                   # shared config defaults
  models/
    bronze/ silver/ gold/     # dbt SQL models + schema.yml tests
  seeds/ macros/ analyses/ snapshots/ tests/
```

## Configuration

Catalog / schema / volume are defined in two places that must stay in sync
(dbt cannot read DAB variables):

1. `databricks.yml` — the `variables` block and per-target overrides (drive the
   setup notebook and the `raw_volume_path` used by bronze models).
2. `dbt_profiles/profiles.yml` — `catalog` / `schema` per dbt output.

Set your SQL warehouse before deploying: edit `http_path` in
`dbt_profiles/profiles.yml`, or export `DBT_HTTP_PATH`
(e.g. `/sql/1.0/warehouses/<warehouse-id>`).

## Deploy & run

```bash
# Validate
databricks bundle validate -t dev

# Deploy to the dev target
databricks bundle deploy -t dev

# Run the job (stages raw data, then dbt build)
databricks bundle run fsi_credit_dbt_job -t dev
```

## Local dbt development

```bash
pip install -r requirements-dev.txt
dbt init          # create your own ~/.dbt/profiles.yml with a warehouse http_path
dbt deps
dbt build         # or: dbt run / dbt test
```

* dbt docs: https://docs.getdbt.com/docs/build/projects
* DAB docs: https://docs.databricks.com/dev-tools/bundles/index.html

<!-- CI/CD end-to-end trigger: verify pipeline -->
