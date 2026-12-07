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

The analytical layer consists of a calendar, a current account dimension, a historical account dimension and two fact tables. Account history is maintained through a dbt snapshot.

## Raw data ingestion

The ingestion script checks the file headers, row structure and source identifiers before loading the data. Source columns are stored as text, with their original names and values. Data type conversions and NULL handling belong to the cleansed layer.

Each table has a primary key based on its source identifier. New records are inserted and changed records are updated. Unchanged records are left untouched. Records missing from a subsequent file are retained because the assignment describes growing sources; deletion handling is not assumed.

All three tables are loaded in one database transaction. A failure rolls back the load.

## Running the project

Create a dedicated Python virtual environment with `python -m venv .venv`, activate it with `.\.venv\Scripts\Activate.ps1` and install the pinned dependencies with `python -m pip install -r requirements.txt`. Create a dedicated PostgreSQL database named `loan_portfolio` in pgAdmin before running the loader. 

From the project directory in PowerShell, with the virtual environment activated:

```powershell
python scripts/run_pipeline.py
```

The script prompts for the PostgreSQL password if it is not already set for the terminal session. It runs the raw loader and then dbt build, stopping if either fails. dbt State is disabled for local execution. The default connection is localhost:5432, user postgres. Set PGHOST, PGPORT or PGUSER in the environment if needed. No password is stored in the project.

On an empty database, the first load should insert 499, 4,657 and 1,475 records. A second load with unchanged files should report zero inserted or updated records in all three tables.

## Cleansed layer

The staging models are views in the `cleansed` schema. They preserve all source columns and rows, standardize names and convert populated identifiers, monetary amounts and dates to suitable PostgreSQL types.

Literal NULL and empty strings become SQL NULL. Decimal commas become decimal points before conversion to numeric, without rounding. The cancellation date identifier -1 becomes NULL because the corresponding cancellation date is missing. Other identifiers are not recoded. Date identifiers remain numeric keys; actual date columns use the date type. Columns with no observed values retain text unless their meaning establishes a type (such as maturity date or repayment rate).

Tests cover source row counts, unique and required keys, account relationships, balance grain and agreement between account dates and date identifiers. Views do not persist duplicate rows on repeated execution.

## Analytical layer

| Model | Grain |
| --- | --- |
| dim_loan_account_identity | One current row per loan account |
| dim_loan_account | One observed version of a loan account |
| dim_date | One calendar day |
| fct_loan_balance | One source balance record per account and reporting date |
| fct_loan_transaction | One source transaction |

The analytical models are tables rebuilt from their dependencies. For the small proof-of-concept dataset, this is simpler than maintaining incremental fact models. The snapshot is persistent and must not be dropped during normal execution.

Both facts retain their source identifiers and all cleansed columns. The account identifier links them to the current account dimension. The date dimension covers complete calendar years spanning all available source dates, including maturity dates.

Amounts in SEK are used for portfolio-level reporting. Original currency amounts and signs are retained. Balances are point-in-time measures and must not be summed across dates. Product identifiers in the balance records are retained independently of the current account product.

## Account history

The snapshot uses the check strategy with the loan account identifier as its unique key. All cleansed attributes are checked for changes. A change closes the previous observed version and creates a new one. An unchanged account does not acquire another version.

The historical dimension exposes the snapshot version key, validity timestamps and current flag. The source does not establish historical effective dates for account attributes. Existing facts predate the first snapshot; joining them to a supposed historical version would give a misleading impression of precision. Instead, the facts join to the stable account identifier in the current account dimension. Historical versions can be examined separately through that same identifier. Current account filters describe current attributes, not necessarily attributes at the transaction or balance date.

## Verification

The initial raw load inserted 6,631 records. A second load reported zero inserts or updates. PostgreSQL connectivity and the first cleansed build were verified on the development machine: all three models and all 19 data tests passed.

The analytical tests check keys, relationships, date coverage, current account versions, non-overlapping validity periods and complete row reconciliation. Both complete dbt builds passed on 27 November 2026: 8 models, 1 snapshot and 50 data tests (59 successful tasks each). The first snapshot created 499 versions; the second created none. All five analytical table counts matched expectations.

### Repeatability and history test

```powershell
python scripts/verify_pipeline.py
```

The verification script creates a uniquely named temporary PostgreSQL database using the configured user (which needs CREATE DATABASE permission). It runs the complete pipeline twice and compares the row counts and SHA-256 hashes of the complete row contents of all 12 relations. It then changes one invoice fee in the isolated raw table and builds the transformations twice, checking that the previous version is retained, the new version is current, the facts are unchanged and the second build adds no version.

The original CSV files and the assignment database are not modified by the test. The temporary database is removed at the end, and a successful result is saved in `verification/pipeline_verification.json`. The controlled change test is not yet verified on the development machine.
