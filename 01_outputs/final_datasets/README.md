# Final Datasets

This folder contains the canonical CSV datasets used for analysis and workbook sync.

| File | Rows | Notes |
|---|---:|---|
| `BHOB_raw_social_posts_template.csv` | 553 | Instagram and TikTok `social_post` rows plus collection targets |
| `BHOB_raw_comments_reviews_template.csv` | 1,411 | Marketplace reviews, social comments, metadata and collection targets |

## Evidence Notes

- `collection_target` rows are placeholders and should not be counted as evidence.
- `marketplace_metadata` rows are shop-level metadata and should not be treated as individual review sentiment.
- Shopee review rows have been cleaned for product-specification blocks, seller-response-only rows, footer text, media-only fragments and username-like tokens.

## Sync

After changing either CSV, run the workbook sync script from the project root:

```bash
python3 "02_code/sync_final_datasets_to_workbooks.py"
```
