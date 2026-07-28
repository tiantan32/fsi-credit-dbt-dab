# Databricks notebook source
dbutils.widgets.dropdown("reset_all_data", "false", ["true", "false"], "Reset all data")
dbutils.widgets.text("catalog", "main", "Catalog")
dbutils.widgets.text("schema", "fsi_credit_decisioning", "Schema")
dbutils.widgets.text("volume_name", "credit_raw_data", "Volume Name")

reset_all_data = dbutils.widgets.get("reset_all_data") == "true"

# COMMAND ----------

# MAGIC %run ../config

# COMMAND ----------

# MAGIC %md
# MAGIC ## Setup catalog, schema, and volume
# MAGIC Self-contained setup — no external dependency on dbdemos global setup.

# COMMAND ----------

# Use existing catalog, create schema and volume
spark.sql(f"USE CATALOG `{catalog}`")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{catalog}`.`{schema}`")
spark.sql(f"USE SCHEMA `{schema}`")
spark.sql(f"CREATE VOLUME IF NOT EXISTS `{catalog}`.`{schema}`.`{volume_name}`")

# Grant permissions for shared use (best-effort)
for grant_sql in [
    f"GRANT USE SCHEMA ON SCHEMA `{catalog}`.`{schema}` TO `account users`",
    f"GRANT READ VOLUME ON VOLUME `{catalog}`.`{schema}`.`{volume_name}` TO `account users`",
]:
    try:
        spark.sql(grant_sql)
    except Exception as e:
        print(f"Could not set permission (may require admin): {e}")

# COMMAND ----------

folder = f"/Volumes/{catalog}/{schema}/{volume_name}"

def is_folder_empty(folder_path):
    try:
        return len(dbutils.fs.ls(folder_path)) == 0
    except:
        return True

data_missing = any(is_folder_empty(f"{folder}/{sub}") for sub in [
    "credit_bureau", "internalbanking/account", "fund_trans", "telco"
])

# COMMAND ----------

import requests
import io

if reset_all_data or data_missing:
    print("Data missing or reset requested — downloading data...")
    if reset_all_data:
        assert len(folder) > 15 and folder.startswith("/Volumes/")
        dbutils.fs.rm(folder, True)
        spark.sql(f"CREATE VOLUME IF NOT EXISTS `{catalog}`.`{schema}`.`{volume_name}`")

    def download_git_folder(dest_folder, repo_owner, repo_name, repo_path):
        """Download files from GitHub repo into a UC Volume (serverless-compatible)."""
        from databricks.sdk import WorkspaceClient
        w = WorkspaceClient()

        api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents{repo_path}"
        response = requests.get(api_url, timeout=30)
        if response.status_code != 200:
            print(f"  Warning: Could not list {api_url}: {response.status_code}")
            return
        files = response.json()
        if not isinstance(files, list):
            files = [files]
        count = 0
        for f in files:
            if f.get("type") != "file":
                continue
            fname = f["name"]
            # Skip non-data files (NOTICE, LICENSE, README, etc.)
            if not (fname.endswith(".parquet") or fname.endswith(".csv") or fname.endswith(".json")):
                continue
            r = requests.get(f["download_url"], timeout=120)
            r.raise_for_status()
            volume_rel = dest_folder.replace("/Volumes/", "")
            w.files.upload(f"/Volumes/{volume_rel}/{fname}", io.BytesIO(r.content), overwrite=True)
            count += 1
        print(f"  Downloaded {count} files to {dest_folder}")

    try:
        # Credit bureau data (CSV → JSON)
        print("Downloading credit bureau...")
        download_git_folder(f"{folder}/credit_bureau_raw", "databricks-demos", "dbdemos-dataset", "/fsi/credit-decisioning/creditbureau")
        spark.read.csv(f"{folder}/credit_bureau_raw", header=True, inferSchema=True) \
            .write.format("json").option("header", "true").mode("overwrite").save(f"{folder}/credit_bureau")
        print("  credit_bureau → JSON done")

        # Internal banking data (customer, account, relationship)
        print("Downloading internal banking...")
        download_git_folder(f"{folder}/internalbanking_raw", "databricks-demos", "dbdemos-dataset", "/fsi/credit-decisioning/internalbanking")
        spark.read.csv(f"{folder}/internalbanking_raw/accounts.csv", header=True, inferSchema=True) \
            .write.format("csv").option("header", "true").mode("overwrite").save(f"{folder}/internalbanking/account")
        spark.read.csv(f"{folder}/internalbanking_raw/customer.csv", header=True, inferSchema=True) \
            .write.format("csv").option("header", "true").mode("overwrite").save(f"{folder}/internalbanking/customer")
        spark.read.csv(f"{folder}/internalbanking_raw/relationship.csv", header=True, inferSchema=True) \
            .write.format("csv").option("header", "true").mode("overwrite").save(f"{folder}/internalbanking/relationship")
        print("  internalbanking → CSV done")

        # Fund transfer data (JSON from Kafka)
        print("Downloading fund transfers...")
        download_git_folder(f"{folder}/fund_trans", "databricks-demos", "dbdemos-dataset", "/fsi/credit-decisioning/kafka/fund_trans/incoming-data-json-small")
        print("  fund_trans → JSON done")

        # Telco partner data
        print("Downloading telco data...")
        download_git_folder(f"{folder}/telco", "databricks-demos", "dbdemos-dataset", "/fsi/credit-decisioning/telcodata")
        print("  telco done")

        print("Data download and conversion complete!")
    except Exception as e:
        print(f"Error downloading data: {e}")
        raise e

# COMMAND ----------

# MAGIC %md
# MAGIC ## Save feature definitions table

# COMMAND ----------

def save_features_def():
    features = """feature,definition
    sent_amt_avg_6m,Outgoing average transaction amount in last 6 months
    ratio_txn_amt_3m_12m,Ratio of total transaction amount between last 3 months and 12 months
    ratio_txn_amt_6m_12m,Ratio of total transaction amount between last 6 months and 12 months
    sent_amt_avg_12m,Outgoing average transaction amount in last 12 months
    dist_payer_cnt_12m,Distinct payer count in last 12 months
    tot_rel_bal,Total relationship balance
    revenue_tot,Total revenue
    rcvd_txn_amt_3m,Incoming transaction amount in last 3 months
    rcvd_amt_avg_3m,Incoming average transaction amount in last 3 months
    dist_payer_cnt_6m,Distinct payer count in last 6 months
    rcvd_txn_cnt_6m,Incoming transaction count in last 6 months
    tot_txn_amt_6m,Total transaction amount in last 6 months
    tot_txn_amt_3m,Total transaction amount in last 3 months
    balance_usd,Account balance in USD
    available_balance_usd,Available balance in USD
    sent_txn_amt_3m,Outgoing transaction amount in last 3 months
    sent_amt_avg_3m,Outgoing average transaction amount in last 3 months
    dist_payer_cnt_3m,Distinct payer count in last 3 months
    rcvd_txn_cnt_3m,Incoming transaction count in last 3 months
    overdraft_number,Overdraft count
    total_deposits_number,Total deposit count
    avg_balance,Customer account balance
    num_accs,Account count
    sent_txn_cnt_6m,Outgoing transaction count in last 6 months
    sent_txn_amt_6m,Outgoing transaction amount in last 6 months
    total_UT,Total Unit Trusts amount
    customer_revenue,Customer revenue
    education,Education level
    tenure_months,Banking tenure
    product_cnt,Product count
    avg_phone_bill_amt_lst12mo,Telco - Average phone bill amount in last 12 months
    dist_payee_cnt_12m,Distinct payee count in last 12 months
    rcvd_amt_avg_12m,Incoming average transaction amount in last 12 months
    dist_payee_cnt_6m,Distinct payee count in last 6 months
    marital_status,Marital status
    months_current_address,Months in current home address
    revenue_12m,Last 12 months revenue
    income_annual,Annual income
    tot_txn_cnt_3m,Total transaction count in last 3 months
    tot_txn_amt_12m,Total transaction amount in last 12 months
    tot_txn_cnt_12m,Total transaction count in last 12 months
    tot_txn_cnt_6m,Total transaction count in last 6 months
    total_deposits_amount,Total deposit amount
    total_equity_amount,Total equity amount
    tot_assets,Total assets
    overdraft_balance_amount,Overdraft balance amount
    pct_increase_annual_number_of_delays_last_3_year,Telco - Percentage increase in annual number of payment delays in last 3 years
    phone_bill_amt,Telco - Last phone bill amount
    dist_payee_cnt_3m,Distinct payee count in last 3 months
    sent_txn_cnt_3m,Outgoing transaction count in last 3 months
    rcvd_txn_cnt_12m,Incoming transaction count in last 12 months
    rcvd_txn_amt_12m,Incoming transaction amount in last 12 months
    sent_txn_cnt_12m,Outgoing transaction count in last 12 months
    sent_txn_amt_12m,Outgoing transaction amount in last 12 months
    is_pre_paid,Telco - Whether prepaid package or not
    number_payment_delays_last12mo,Telco - Number of payment delays in last 12 months
    rcvd_txn_amt_6m,Incoming transaction amount in last 6 months
    rcvd_amt_avg_6m,Incoming average transaction amount in last 6 months
    months_employment,Months in employment
    is_resident,Whether the customer is a resident
    age,Customer age"""

    from io import StringIO
    import pandas as pd
    df = pd.read_csv(StringIO(features), sep=",", header=0)
    spark.createDataFrame(df).write.mode("overwrite").saveAsTable("feature_definitions")

if reset_all_data or not spark.catalog.tableExists("feature_definitions"):
    save_features_def()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Done
# MAGIC Raw data now lands in the volume as JSON/CSV files. The dbt job builds the
# MAGIC bronze/silver/gold models on top of these files (see `src/models/`).
print("Setup complete. Raw data staged in the volume; run the dbt job to build models.")
