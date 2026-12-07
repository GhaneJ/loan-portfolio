# Loan Portfolio – End-to-End ELT

Assignment 2 · DE25 · Nackademin  
Datafångst, migrering och förädling

## Introduction

The project prepares loan account, balance and transaction data for reporting in Power BI. PostgreSQL stores the data and dbt handles the transformations.

## Source data

| File | Records | Description |
| --- | ---: | --- |
| Raw_Loan_Account(1).csv | 499 | Loan account details |
| Raw_Loan_Balance(1).csv | 4,657 | Periodic balances |
| Raw_Loan_Transaction(1).csv | 1,475 | Individual transactions |

The original files are stored in `data/raw`. They use semicolon delimiters, decimal commas and literal NULL markers.

## Architecture

The pipeline consists of a raw layer, a cleansed layer and an analytical layer. Power BI connects to the analytical layer.

The planned analytical model consists of a date dimension, a historical loan account dimension and separate fact tables for balances and transactions. Account history will be maintained through dbt snapshots. Since the source contains no account version timestamps, historical tracking will begin when the pipeline is first run.

## Raw data ingestion

The ingestion script checks the file headers, row structure and source identifiers before loading the data. Source columns are stored as text, with their original names and values. Data type conversions and NULL handling belong to the cleansed layer.

Each table has a primary key based on its source identifier. New records are inserted and changed records are updated. Unchanged records are left untouched. Records missing from a subsequent file are retained because the assignment describes growing sources; deletion handling is not assumed.

All three tables are loaded in one database transaction. A failure rolls back the load.

## Running the project

Use the existing dbt PostgreSQL Python environment. Create a dedicated PostgreSQL database named `loan_portfolio` in pgAdmin before running the loader. Do not reuse the training database.

From the project directory in PowerShell 7:

```powershell
python scripts/load_raw.py --validate-only
$env:PGPASSWORD = Read-Host "PostgreSQL password" -MaskInput
dbt debug --profiles-dir config
python scripts/load_raw.py
python scripts/load_raw.py
Remove-Item Env:PGPASSWORD
```

The default connection is localhost:5432, user postgres. Set PGHOST, PGPORT or PGUSER in the environment if needed. No password is stored in the project.

On an empty database, the first load should insert 499, 4,657 and 1,475 records. The second load with unchanged files should report zero inserted or updated records in all three tables.

## Project status

The raw ingestion code is prepared and the supplied CSV files have been validated locally. PostgreSQL execution still needs verification. Cleansed models, historical tracking, analytical models and reporting will be implemented in later stages.
