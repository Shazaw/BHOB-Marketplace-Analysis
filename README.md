# BHOB Digital Market Observation

This repository contains the cleaned evidence workspace for the BHOB strategic web scraping and digital market observation project.

Use `00_START_HERE.md` for the detailed project index. This `README.md` is the root-level navigation and maintenance guide.

## Current Status

The evidence collection gates are populated, the workbooks are synced with the canonical CSV datasets, and the final deliverable reports are in [`01_outputs/reports/Final Reports/`](01_outputs/reports/Final%20Reports/).

| Dataset | Rows | Location |
|---|---:|---|
| Social posts | 553 | `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv` |
| Comments and reviews | 1,411 | `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv` |
| Main workbook raw social posts | 553 | `01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet.xlsx` |
| Main workbook raw comments/reviews | 1,411 | `01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet.xlsx` |

Current real evidence counts:

| Evidence Type | Count |
|---|---:|
| Marketplace review rows | 1,061 |
| Instagram social post rows | 327 |
| TikTok social post rows | 220 |
| Instagram social comment rows | 250 |
| TikTok social comment rows | 84 |

BHOB marketplace review density remains sparse: 4 Tokopedia review rows and 0 valid Shopee review rows after cleanup.

## Folder Map

| Folder | Purpose |
|---|---|
| `01_outputs/` | Canonical deliverables: final datasets, workbooks and final reports |
| `02_code/` | Notebook, collectors, cleanup scripts and workbook sync code |
| `03_references/` | External consulting/reference proposal PDFs |
| `04_BHOB_information/` | BHOB source PDFs, brief, work plan, guidelines and interview answers |
| `05_intermediate_evidence/` | Browser/static collection artifacts and cleanup backups retained for auditability |
| `99_archive/` | Non-canonical generated cache files and archived working notes retained instead of deleted |
| `.playwright-mcp/` | Tool-generated Playwright diagnostic logs, not canonical evidence |

## Root Files

| File | Purpose |
|---|---|
| `README.md` | Root navigation and maintenance guide |
| `00_START_HERE.md` | Detailed project index and evidence gate status |
| `opencode.json` | Local OpenCode/CDP project configuration |

## Canonical Outputs

| Purpose | File |
|---|---|
| Customer profiling final report | [`01_outputs/reports/Final Reports/BHOB_Indonesian_Customer_Profiling.pdf`](01_outputs/reports/Final%20Reports/BHOB_Indonesian_Customer_Profiling.pdf) |
| Marketplace needs/wants final report | [`01_outputs/reports/Final Reports/BHOB_Marketplace_Customer_Needs_Wants_Mapping.pdf`](01_outputs/reports/Final%20Reports/BHOB_Marketplace_Customer_Needs_Wants_Mapping.pdf) |
| Final report LaTeX sources | [`01_outputs/reports/Final Reports/`](01_outputs/reports/Final%20Reports/) |
| Review/comment dataset | `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv` |
| Social post dataset | `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv` |
| Main workbook | `01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet.xlsx` |
| Synced workbook copy | `01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet_updated.xlsx` |

## Sync Command

Run this after editing canonical CSV files:

```bash
python3 "02_code/sync_final_datasets_to_workbooks.py"
```

The sync script updates both workbook copies from the CSVs in `01_outputs/final_datasets/`.

## Evidence Boundary

- Public browser-rendered evidence only for Instagram, TikTok and Shopee.
- No passwords, cookies, storage state, private content, hidden endpoints or CAPTCHA bypass artifacts are stored.
- Intermediate artifacts are retained for auditability but are not the canonical analysis dataset.
- Rows with `record_type=collection_target` or `marketplace_metadata` are not real comment/review evidence.

## Where To Start

1. Read `00_START_HERE.md` for the detailed project index and evidence gate status.
2. Use [`01_outputs/reports/Final Reports/`](01_outputs/reports/Final%20Reports/) for final deliverables.
3. Use the canonical CSVs in `01_outputs/final_datasets/` for analysis.
4. Use the workbook files in `01_outputs/workbooks/` when Excel format is required.
5. Use `99_archive/report_notes/` only when older collection notes or QC checkpoints are needed.
