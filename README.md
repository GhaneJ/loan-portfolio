# Loan Portfolio – End-to-End ELT

Assignment 2 · DE25 · Nackademin  
Datafångst, migrering och förädling

## Introduction

In this assignment, I built an ELT pipeline using Python, PostgreSQL and dbt to prepare loan account, balance and transaction data for an interactive Power BI report.

## Source data

| File | Records | Description |
| --- | ---: | --- |
| `Raw_Loan_Account(1).csv` | 499 | Loan account details |
| `Raw_Loan_Balance(1).csv` | 4,657 | Periodic balances |
| `Raw_Loan_Transaction(1).csv` | 1,475 | Individual transactions |

I kept the original CSV files unchanged in `data/raw`. They use semicolon delimiters, decimal commas and literal NULL markers.

## Data ingestion and cleansing

I divided the PostgreSQL database into three data processing schemas: `raw`, `cleansed` and `analytics`. I use a separate `snapshots` schema to maintain historical loan account records. Power BI reads exclusively from the `analytics` schema.

The Python loader validates file headers, row structure and source identifiers. It stores the original values as text in the raw tables. Each table has a primary key based on its source identifier. New records are inserted, changed records are updated and unchanged records are left untouched. I retain records absent from subsequent files because the assignment describes growing sources. All three tables are loaded in a single database transaction.

In the cleansed layer, I use three dbt views to standardize column names and convert values to appropriate data types. Empty strings and literal NULL values become SQL NULL. Decimal commas are converted without rounding, and the missing cancellation date identifier (`-1`) becomes NULL. All source rows and columns are preserved.

## Analytical model

| Model | Grain |
| --- | --- |
| `dim_loan_account_identity` | One current row per loan account |
| `dim_loan_account` | One observed version of a loan account |
| `dim_date` | One calendar day |
| `fct_loan_balance` | One balance record per account and reporting date |
| `fct_loan_transaction` | One individual transaction |

I materialized the analytical models as tables. Rebuilding them is sufficient for this dataset, while the snapshot is retained between executions. Both fact tables preserve the cleansed source columns and identifiers. The date dimension covers complete calendar years from the earliest to the latest source date, including maturity dates.

### Historical account information

I used a dbt snapshot with the `check` strategy and `loan_account_id` as the unique key to implement Slowly Changing Dimension Type 2 (SCD Type 2). The snapshot compares all cleansed account attributes. When an attribute changes, the previous version is closed and a new version is created. Unchanged accounts retain their existing versions.

The source does not contain historical effective dates for account attributes, and the supplied fact records predate the first snapshot. I therefore link both fact tables to the stable account ID in the current account dimension, rather than assigning unverified historical versions to earlier events. Historical versions are available separately with their validity timestamps and current-version flag.

## Power BI report

I imported the five analytical tables into Power BI and created five active, single-direction, one-to-many relationships. I marked the Date table using `full_date` and defined explicit DAX measures for the reporting calculations.

The report includes a Welcome page and five analytical pages:

| Page | Content |
| --- | --- |
| Portfolio | Loan accounts, latest balance and monthly balance development |
| Transactions | Transaction count, signed amounts, absolute volume and transaction types |
| Products | Account coverage, balances and transaction activity by current product |
| Account lifecycle | Account openings, cancellations and account register |
| Account history | Observed account versions and validity intervals |

The navigation and page-specific filters allow the user to explore the four required metrics: Loan Account, Loan Transaction, Transaction Amount and Loan Balance.

I kept the transaction period (January–May 2023) separate from the balance period (June 2023–May 2024). The loan account measure counts distinct supplied account IDs. For portfolio-level amounts, I use SEK and preserve the original transaction signs. Absolute transaction volume is reported separately.

Loan balances are calculated at the latest available reporting date in the selected period, not summed across dates. I use a common snapshot date across products. A missing balance is displayed as blank, while an actual zero remains zero. Product comparisons use current account attributes, which may differ from the product recorded on the original fact date.

## Verification

On 27 November 2026, I verified the full pipeline. The first raw load inserted 6,631 records; a second load inserted or updated none. The complete dbt builds passed all 59 operations: eight models, one snapshot and 50 data tests. The tests cover keys, relationships, row reconciliation, date consistency, balance grain and account validity intervals.

### Idempotency and account history

I ran the automated verification in a separate PostgreSQL database to avoid changing the assignment data.

| Test | Result |
| --- | --- |
| Repeated execution with unchanged data | Identical row counts and SHA-256 content hashes across all 12 relations |
| Initial snapshot | 499 versions |
| Invoice fee change on account 1 (5 to 6) | One additional version; previous version retained and new version current |
| Repeated execution after the change | No additional version |
| Balance and transaction facts | Unchanged |

All four isolated verification builds passed. The temporary database was removed after testing. The original source files and assignment database were not modified by the test. The actual terminal output and detailed verification results are included under `verification` in the submission.

### Power BI reconciliation

On 29 November 2026, I ran the baseline DAX query in Power BI Desktop. All 88 checks passed, including product and account filters, monthly transaction and balance results, account openings and cancellations, transaction types and empty reporting periods.

| Measure | Verified baseline |
| --- | ---: |
| Loan Accounts | 499 |
| Loan Transactions | 1,475 |
| Transaction Amount SEK | -14,555,498.24038 |
| Transaction Volume SEK | 18,790,907.20158 |
| Loan Balance SEK | 54,546,288.05054 |
| Balance Reporting Date | 2024-05-12 |
| Accounts in Balance Snapshot | 287 |
| Account Versions | 499 |
| Historical Versions | 0 |
| Accounts Cancelled | 212 |

The financial checks use a tolerance of 0.01 SEK. The baseline query and reference values are included in `verification/powerbi_baseline.dax` and `verification/powerbi_expected.csv`.

I also checked the Welcome navigation, product filtering on Portfolio and Products, month selection on Transactions, the 2023 cancellation tooltip and the account-history KPI response to selecting an account. The report contains no simulated historical changes; the history test was performed separately.

## Running the project

I used Python 3.13.15 and PostgreSQL on Windows. The Python dependencies are pinned in `requirements.txt`.

Create a PostgreSQL database named `loan_portfolio`. In PowerShell, from the extracted dbt project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/run_pipeline.py
```

The orchestration script runs the loader followed by `dbt build` and stops on failure. The default database connection is `localhost:5432` with user `postgres`. Set `PGHOST`, `PGPORT` or `PGUSER` if needed. The script prompts for the password unless `PGPASSWORD` is already set. No password is stored in the project.

To repeat the automated verification, run:

```powershell
python scripts/verify_pipeline.py
```

The database user needs permission to create a temporary database. The script saves successful verification results to `verification/pipeline_verification.json`. dbt State is disabled for local execution; the installed dbt version reports a non-blocking environment variable deprecation warning.

The submitted Power BI report uses Import mode. It can be explored using the saved data without a database connection. Refreshing requires access to the PostgreSQL database. The baseline DAX query can be run in DAX query view against the unchanged source sample.
