# Code

This folder contains the notebook, collectors, cleanup scripts and sync utilities used to build the current deliverables.

## Key Files

| File | Purpose |
|---|---|
| `BHOB_Digital_Market_Observation_Workflow.ipynb` | Main workflow notebook and analysis scaffold |
| `sync_final_datasets_to_workbooks.py` | Syncs canonical CSVs into both workbook copies |
| `collect_instagram_visible_dom.mjs` | Browser-rendered public Instagram collector |
| `collect_tiktok_visible_dom.mjs` | Browser-rendered public TikTok collector |
| `collect_shopee_product_links.mjs` | Collects visible public Shopee product URLs |
| `collect_shopee_visible_dom.mjs` | Collects visible public Shopee review text |
| `clean_tiktok_rows.mjs` | Removes bad early TikTok fallback rows |
| `clean_shopee_rows.mjs` | Cleans Shopee review rows and privacy-sensitive fragments |
| `chrome_cdp_bridge.ps1` | Windows CDP bridge helper for WSL/Kali collection |
| `create_bhob_workflow_deliverables.py` | Original generator/source script retained for provenance |

## Notes

- Current canonical outputs live in `../01_outputs/`.
- Do not run generator scripts over current outputs unless that is intentional.
- Browser collectors rely on normal public UI visibility and do not store credentials, cookies or storage state.
