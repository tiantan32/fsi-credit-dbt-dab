# Databricks notebook source
# MAGIC %md
# MAGIC ## Configuration file
# MAGIC
# MAGIC Configuration for the FSI Credit Decisioning demo.
# MAGIC When deployed via Databricks Asset Bundles, these values are overridden by job/task parameters.

# COMMAND ----------

# Read from task/widget parameters if available, otherwise use defaults
try:
    catalog = dbutils.widgets.get("catalog")
except:
    catalog = "main"

try:
    schema = dbutils.widgets.get("schema")
except:
    schema = "fsi_credit_decisioning"

db = dbName = schema

try:
    volume_name = dbutils.widgets.get("volume_name")
except:
    volume_name = "credit_raw_data"
