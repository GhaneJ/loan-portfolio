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

Create a dedicated Python virtual environment with `python -m venv .venv`, activate it with `.\.venv\Scripts\Activate.ps1` and install the pinned dependencies with `python -m pip install -r requirements.txt`. Create a dedicated PostgreSQL database named `loan_portfolio` in pgAdmin before running the loader. 

From the project directory in PowerShell 7:

```powershell
python scripts/load_raw.py --validate-only
$env:PGPASSWORD = Read-Host "PostgreSQL password" -MaskInput
dbt debug --profiles-dir config
python scripts/load_raw.py
python scripts/load_raw.py
dbt build --profiles-dir config --select staging
Remove-Item Env:PGPASSWORD
```

The default connection is localhost:5432, user postgres. Set PGHOST, PGPORT or PGUSER in the environment if needed. No password is stored in the project.

On an empty database, the first load should insert 499, 4,657 and 1,475 records. The second load with unchanged files should report zero inserted or updated records in all three tables.

## Cleansed layer

The staging models are views in the `cleansed` schema. They preserve all source columns and rows, standardize names and convert populated identifiers, monetary amounts and dates to suitable PostgreSQL types.

Literal NULL and empty strings become SQL NULL. Decimal commas become decimal points before conversion to numeric, without rounding. The cancellation date identifier -1 becomes NULL because the corresponding cancellation date is missing. Other identifiers are not recoded. Date identifiers remain numeric keys; actual date columns use the date type. Columns with no observed values retain text unless their meaning establishes a type (such as maturity date or repayment rate).

Tests cover source row counts, unique and required keys, account relationships, balance grain and agreement between account dates and date identifiers. Views do not persist duplicate rows on repeated execution.

## Project status

The first raw load inserted 6,631 records. A second execution against unchanged sources reported zero inserts or updates. Database connectivity was verified on PostgreSQL 18 with dbt Core 1.12.7.

The cleansed models are prepared. Their execution and tests are pending in the target database. Historical tracking, analytical models and reporting remain to be implemented.
