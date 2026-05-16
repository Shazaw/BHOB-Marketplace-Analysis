# BHOB Web Scraping Project Index

Use `README.md` for root navigation and this file for the detailed project index.

## Folder Order

| Folder | Purpose |
|---|---|
| `01_outputs/` | Current deliverables, final datasets, workbooks and evidence reports |
| `02_code/` | Notebook and Python workflow/generator code |
| `03_references/` | External consulting/reference proposal PDFs |
| `04_BHOB_information/` | BHOB source documents, brief, work plan, brand guidelines and interview answers |
| `05_intermediate_evidence/` | Intermediate marketplace expansion files kept for auditability |
| `99_archive/` | Non-essential generated cache files retained instead of deleted |

## Current Output Files

| File | Location | Notes |
|---|---|---|
| Final review/comment dataset | `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv` | Contains 1,061 real `marketplace_review` rows, 250 real Instagram `social_comment` rows and 84 real TikTok `social_comment` rows plus metadata/target rows |
| Social post dataset | `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv` | Contains 327 real Instagram `social_post` rows, 220 real TikTok `social_post` rows and 6 target rows |
| Main workbook | `01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet.xlsx` | Synced with latest CSVs |
| Workbook copy | `01_outputs/workbooks/BHOB_Digital_Market_Observation_Spreadsheet_updated.xlsx` | Synced backup/copy |
| Phase 2 summary | `01_outputs/reports/BHOB_phase2_collection_summary.md` | Current evidence counts and synthesis gate status |
| Final evidence audit | `01_outputs/reports/BHOB_final_evidence_audit.md` | Canonical CSV and workbook QC audit before synthesis |
| Marketplace expansion notes | `01_outputs/reports/BHOB_marketplace_review_expansion_notes.md` | Product-page counts, inaccessible pages and BHOB proof-density diagnosis |
| Social collection notes | `01_outputs/reports/BHOB_social_collection_notes.md` | Instagram access result and manual collection workflow |
| TikTok collection summary | `01_outputs/reports/BHOB_tiktok_collection_summary.md` | TikTok evidence counts, access notes and platform-specific patterns |
| Shopee collection summary | `01_outputs/reports/BHOB_shopee_collection_summary.md` | Shopee visible-review counts, access notes, cleanup notes and marketplace comparison |
| Competitor ecosystem notes | `01_outputs/reports/competitor_ecosystem_notes.md` | Ecosystem/source notes for active competitor scope |

## Evidence Status

| Evidence Type | Current Count | Status |
|---|---:|---|
| Real marketplace review rows | 1,061 | Expanded marketplace threshold met with Tokopedia plus Shopee |
| BHOB marketplace review rows | 4 | Scarce; Shopee added 0 valid visible rows, so document as digital proof-density gap |
| Sensatia Botanicals marketplace review rows | 357 | Target met |
| Utama Spice marketplace review rows | 350 | Target met |
| The Body Shop Indonesia marketplace review rows | 350 | Target met |
| Real Instagram/TikTok post rows | 547 | Instagram benchmark plus focused TikTok triangulation met with browser-assisted public collection |
| Real Instagram/TikTok comment rows | 334 | Social comment target met with Instagram and TikTok visible public comments |
| Non-evidence comments/reviews rows | 16 | Do not count as real evidence |
| Social collection target rows | 6 | Targets only; do not count as real evidence |

## Code

| File | Location | Notes |
|---|---|---|
| Colab/workflow notebook | `02_code/BHOB_Digital_Market_Observation_Workflow.ipynb` | Updated with expanded evidence-quality fields and TikTok evidence checkpoint |
| Instagram visible-DOM collector | `02_code/collect_instagram_visible_dom.mjs` | CDP bridge collector used for browser-rendered Instagram evidence |
| TikTok visible-DOM collector | `02_code/collect_tiktok_visible_dom.mjs` | CDP bridge collector used for browser-rendered TikTok posts/comments |
| Shopee visible-DOM collector | `02_code/collect_shopee_visible_dom.mjs` | CDP bridge collector used for browser-rendered public Shopee reviews |
| Shopee product-link collector | `02_code/collect_shopee_product_links.mjs` | Collects visible public Shopee product URLs before review sampling |
| Shopee cleanup script | `02_code/clean_shopee_rows.mjs` | Removes product-specification, seller-response-only, footer/recommendation and media/user fragments from Shopee rows |
| Workbook sync script | `02_code/sync_final_datasets_to_workbooks.py` | Syncs canonical CSVs into both workbook copies |
| Python generator | `02_code/create_bhob_workflow_deliverables.py` | Original workflow generator/source code; current canonical outputs are in `01_outputs/` |

## BHOB Information

BHOB source materials are in `04_BHOB_information/`:

| File | Purpose |
|---|---|
| `[01] BHOB Problem Defition.pdf` | Problem definition/source brief |
| `[02] Initial Work Plan BHOB.pdf` | Initial work plan |
| `BHOB Brand CAMPAIGN Guidelines.pdf` | Brand/campaign guidelines |
| `BHOB Brand CAMPAIGN Guidelines (1).pdf` | Oversized duplicate or alternate copy retained locally; excluded from git unless Git LFS is available |
| `BHOB_180DC_Interview_Answer.pdf` | Interview answers/client context |

## References

External reference PDFs are in `03_references/`:

| File |
|---|
| `BCG Proposal.pdf` |
| `Deloitte Proposal.pdf` |
| `Mckinsey Proposal.pdf` |

## Intermediate Evidence

The brand-specific Tokopedia marketplace expansion files are kept in `05_intermediate_evidence/marketplace_expansion/` for auditability. Instagram browser-assisted collection artifacts and overflow/cleanup files are kept in `05_intermediate_evidence/instagram_visible/`. TikTok browser-assisted collection artifacts and cleanup backups are kept in `05_intermediate_evidence/tiktok_visible/`. Shopee product-link, review-run and cleanup artifacts are kept in `05_intermediate_evidence/shopee_visible/`. The merged canonical datasets are in `01_outputs/final_datasets/`.

## Next Work Gate

Marketplace and social evidence gates are now populated; final strategy recommendations may proceed if no further evidence expansion is requested:

| Gate | Required |
|---|---:|
| Instagram/social post benchmark | Met with 327 real categorized post rows |
| TikTok triangulation | Met with 220 real categorized post rows and 84 visible public comment rows |
| Social comment coding | Met with 334 real coded social comments |
| Marketplace review coding | Met with 1,061 rows, but BHOB scarcity must remain explicit |
