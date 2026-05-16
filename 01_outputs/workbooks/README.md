# Workbooks

This folder contains Excel copies of the canonical datasets.

| File | Purpose |
|---|---|
| `BHOB_Digital_Market_Observation_Spreadsheet.xlsx` | Main workbook deliverable |
| `BHOB_Digital_Market_Observation_Spreadsheet_updated.xlsx` | Synced backup/copy |

Both workbook raw sheets are synced from `../final_datasets/`.

Current verified raw sheet counts:

| Sheet | Rows |
|---|---:|
| `raw_social_posts` | 553 |
| `raw_comments_reviews` | 1,411 |

To resync, run from the project root:

```bash
python3 "02_code/sync_final_datasets_to_workbooks.py"
```
