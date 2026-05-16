# Shopee Visible Evidence Artifacts

This folder contains browser-rendered Shopee product-link, review-run and cleanup artifacts.

| File Pattern | Purpose |
|---|---|
| `shopee_product_links_*.json` | Public product URLs discovered from shop pages or collection tabs |
| `shopee_visible_dom_*.json` | Review collection run summaries and product-level observations |
| `BHOB_raw_comments_reviews_before_shopee_cleanup_*.csv` | Cleanup backups before Shopee row filtering |

The final Shopee review rows are merged into `../../01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv`.

Final valid Shopee review rows: Sensatia Botanicals 250, Utama Spice 250, The Body Shop Indonesia 250, BHOB 0.
