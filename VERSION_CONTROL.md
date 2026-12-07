# Version control

The repository imports the actual saved Assignment 2 development milestones in their original order. The commits were created during repository setup, not at the original development dates. The final tree matches the submitted implementation and the editable Ledger v4.1 report. No original development-time Git history is claimed.

## Repository use

- `assignment-2-baseline` identifies the original final import. `main` also includes the private coursework data, finished PBIX and original verification evidence.
- The editable report is `powerbi/Power_BI_data_model_and_dashboard.pbip`.
- The three supplied masked CSVs in `data/raw/`, `powerbi/Loan_Portfolio.pbix` and the original verification JSON and execution log are tracked. A fresh clone includes the inputs and saved report; rebuilding the database and refreshing the report require the environment described in `README.md`. Other raw inputs, PBIX files, caches and temporary outputs remain ignored.
- The DAX validation query, expected financial figures, documentation and report definitions contain source-derived information. Keep the remote private; obtain permission and review all history before any public publication.
- Configure your own Git identity for future commits.

## Future work

Create focused changes, validate them, review the diff, then commit. Do not force-add additional source data, report caches, credentials or other ignored binary report files.

```powershell
git status
git switch -c feature/report-improvement
# Edit and test changes.
git add -p
git commit -m "Describe the change"
```
