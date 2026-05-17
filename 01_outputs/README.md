# Outputs

This folder contains the current canonical deliverables for the BHOB digital market observation project.

## Contents

| Folder | Purpose |
|---|---|
| `final_datasets/` | Canonical CSV datasets used for analysis and workbook sync |
| `reports/` | Final reports and figure assets |
| `workbooks/` | Excel workbooks synced from the canonical CSVs |

## Canonical Files

| Purpose | File |
|---|---|
| Customer profiling final report | `reports/Final Reports/BHOB_Indonesian_Customer_Profiling.pdf` |
| Marketplace needs/wants final report | `reports/Final Reports/BHOB_Marketplace_Customer_Needs_Wants_Mapping.pdf` |
| Review/comment dataset | `final_datasets/BHOB_raw_comments_reviews_template.csv` |
| Social-post dataset | `final_datasets/BHOB_raw_social_posts_template.csv` |
| Main workbook | `workbooks/BHOB_Digital_Market_Observation_Spreadsheet.xlsx` |
| Synced workbook copy | `workbooks/BHOB_Digital_Market_Observation_Spreadsheet_updated.xlsx` |

## Maintenance

Do not manually edit workbook raw sheets unless intentionally diverging from the canonical CSVs. Prefer editing the CSVs and running:

```bash
python3 "../02_code/sync_final_datasets_to_workbooks.py"
```
