# Version control

The repository imports the actual saved Assignment 2 development milestones in their original order. The commits were created during repository setup, not at the original development dates. The final tree matches the submitted implementation and the editable Ledger v4.1 report. No original development-time Git history is claimed.

## Repository use

- `main` contains the completed baseline. `assignment-2-baseline` identifies the final import.
- The editable report is `powerbi/Power_BI_data_model_and_dashboard.pbip`.
- Original CSVs, submitted PBIX, Power BI caches and recorded local pipeline verification outputs are retained locally but ignored by Git. Keep a separate backup. A fresh clone requires the original CSVs in `data/raw/` and a database build and report refresh as described in `README.md`.
- The DAX validation query, expected financial figures, documentation and report definitions contain source-derived information. Keep the remote private; obtain permission and review all history before any public publication.
- Configure your own Git identity for future commits. No remote is configured.

## Future work

Create focused changes, validate them, review the diff, then commit. Do not force-add ignored source data, report caches, credentials or binary report files.

```powershell
git status
git switch -c feature/report-improvement
# Edit and test changes.
git add -p
git commit -m "Describe the change"
```
