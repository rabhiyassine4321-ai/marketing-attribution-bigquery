"""Load the CSV files into the raw layer, without changing them.

python pipeline/load_data.py --target duckdb      # local file, no account needed
python pipeline/load_data.py --target bigquery    # needs GCP_PROJECT_ID and Google credentials
"""
import argparse
import csv
import os
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parents[1]
DATA_FOLDER = PROJECT_FOLDER / "data"
RAW_DATASET = "raw_marketing"
TABLES = ["google_ads", "meta_ads", "hubspot_contacts", "hubspot_deals"]


def load_to_duckdb():
    import duckdb

    connection = duckdb.connect(str(PROJECT_FOLDER / "warehouse.duckdb"))
    connection.execute(f"CREATE SCHEMA IF NOT EXISTS {RAW_DATASET}")
    for table in TABLES:
        connection.execute(
            f"CREATE OR REPLACE TABLE {RAW_DATASET}.{table} AS "
            "SELECT * FROM read_csv(?, header = true, all_varchar = true)",
            [str(DATA_FOLDER / f"{table}.csv")])
        row_count = connection.execute(f"SELECT count(*) FROM {RAW_DATASET}.{table}").fetchone()[0]
        print(f"{table}: {row_count} rows loaded")
    connection.close()


def load_to_bigquery():
    from google.cloud import bigquery

    location = os.getenv("BIGQUERY_LOCATION", "US")
    client = bigquery.Client(project=os.environ["GCP_PROJECT_ID"], location=location)
    dataset = bigquery.Dataset(f"{client.project}.{RAW_DATASET}")
    dataset.location = location
    client.create_dataset(dataset, exists_ok=True)

    for table in TABLES:
        file_path = DATA_FOLDER / f"{table}.csv"
        with open(file_path, newline="", encoding="utf-8") as file:
            column_names = next(csv.reader(file))
        configuration = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            # Everything is loaded as text; dbt converts the types
            schema=[bigquery.SchemaField(name, "STRING") for name in column_names],
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE)
        with open(file_path, "rb") as file:
            job = client.load_table_from_file(
                file, f"{client.project}.{RAW_DATASET}.{table}", job_config=configuration)
        job.result()  # waits for the end and raises an error if the load failed
        print(f"{table}: {job.output_rows} rows loaded")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=["duckdb", "bigquery"], default="duckdb")
    if parser.parse_args().target == "bigquery":
        load_to_bigquery()
    else:
        load_to_duckdb()
