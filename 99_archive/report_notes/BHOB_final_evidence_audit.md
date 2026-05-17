# BHOB Final Evidence Audit

Date: 2026-05-16  
Purpose: quality-control audit before synthesis  
Scope: canonical CSVs and synced workbooks only; no new data collection

## Executive QC Answer

The project has enough real evidence for aggregate customer profiling and marketplace/customer-needs synthesis, with one major caveat: BHOB remains underrepresented in customer-generated evidence, especially marketplace reviews and social comments. The dataset is strong for competitor benchmarking and customer-needs pattern detection, but BHOB-specific customer-language conclusions must remain explicitly low-sample.

| Question | Audit Answer |
|---|---|
| How much real evidence exists? | 1,942 real evidence rows: 547 `social_post` rows, 1,061 `marketplace_review` rows and 334 `social_comment` rows. |
| How much is placeholder/metadata? | 22 non-real-evidence rows: 14 `collection_target` rows across both CSVs and 8 `marketplace_metadata` rows. |
| Were TikTok and Shopee actually added? | Yes. TikTok has 220 social posts and 84 social comments. Shopee has 750 marketplace review rows. |
| Are all brands represented? | Yes for social posts and competitor marketplace/customer evidence. BHOB is represented in social posts but remains thin in marketplace reviews and comments. |
| Is BHOB underrepresented anywhere? | Yes. BHOB has only 4 marketplace review rows, 1 Instagram social comment and 5 TikTok social comments. Shopee added 0 valid BHOB review rows. |
| Evidence limitations remaining? | Instagram/TikTok post-date visibility is limited; Instagram engagement metrics are not visible; BHOB customer-generated evidence is sparse; some Tokopedia text is truncated. |
| Ready for aggregate customer profiling? | Yes, for aggregate and competitor-informed profiling. BHOB-specific customer-language claims must be qualified. |
| Ready for marketplace/customer needs synthesis? | Yes, with BHOB proof-density scarcity treated as a core evidence limitation. |

## Workbook Sync Check

Both workbooks match the canonical CSV row counts.

| Workbook | `raw_social_posts` Rows | `raw_comments_reviews` Rows |
|---|---:|---:|
| `BHOB_Digital_Market_Observation_Spreadsheet.xlsx` | 553 | 1,411 |
| `BHOB_Digital_Market_Observation_Spreadsheet_updated.xlsx` | 553 | 1,411 |

Notebook JSON validation also passed during audit.

## Social Posts CSV Audit

File: `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv`

### Total Rows

| Metric | Count |
|---|---:|
| Total rows | 553 |
| Real `social_post` evidence rows | 547 |
| `collection_target` rows | 6 |

### Count By Record Type

| Record Type | Rows |
|---|---:|
| `social_post` | 547 |
| `collection_target` | 6 |

### Count By Platform

| Platform | Rows |
|---|---:|
| Instagram | 333 |
| TikTok | 220 |

### Count By Brand

| Brand | Rows |
|---|---:|
| Sensatia Botanicals | 151 |
| The Body Shop Indonesia | 147 |
| BHOB | 130 |
| Utama Spice | 125 |

### Count By Account

| Account | Rows |
|---|---:|
| `sensatiabotanicals` | 151 |
| `thebodyshopindo` | 147 |
| `utamaspice` | 125 |
| `bumiherbsoditibali` | 63 |
| `oditibali.official` | 36 |
| `bumiherbs.official` | 31 |

### Count By Platform And Brand

| Platform | Brand | Rows |
|---|---|---:|
| Instagram | Sensatia Botanicals | 91 |
| Instagram | BHOB | 90 |
| Instagram | The Body Shop Indonesia | 87 |
| Instagram | Utama Spice | 65 |
| TikTok | Sensatia Botanicals | 60 |
| TikTok | Utama Spice | 60 |
| TikTok | The Body Shop Indonesia | 60 |
| TikTok | BHOB | 40 |

Real `social_post` rows only, excluding collection targets:

| Platform | Brand | Real Rows |
|---|---|---:|
| Instagram | Sensatia Botanicals | 90 |
| Instagram | BHOB | 87 |
| Instagram | The Body Shop Indonesia | 86 |
| Instagram | Utama Spice | 64 |
| TikTok | Sensatia Botanicals | 60 |
| TikTok | Utama Spice | 60 |
| TikTok | The Body Shop Indonesia | 60 |
| TikTok | BHOB | 40 |

### Date Coverage By Platform

Date coverage is limited by what was visible in the rendered platform UI.

| Platform | Date Quality | Rows |
|---|---|---:|
| Instagram | `visible_accessibility_alt` | 123 |
| Instagram | `not_visible` | 204 |
| Instagram | `not_collected` | 6 |
| TikTok | `not_visible` | 220 |

| Platform | Post Date Present | Post Date Missing Or Not Visible |
|---|---:|---:|
| Instagram | 123 | 210 |
| TikTok | 0 | 220 |

### Social Post Completeness Checks

| Check | Count |
|---|---:|
| Rows with missing `post_url` | 0 |
| Rows with blank `post_date` | 6 |
| Rows with blank `date_quality` | 0 |
| Rows with blank `post_date` or blank `date_quality` | 6 |
| Rows with date unavailable or not collected (`post_date` or `date_quality`) | 430 |
| Rows with missing `content_category` | 6 |
| Rows with missing `interpretation_notes` | 0 |
| Rows that are `collection_target` rather than real evidence | 6 |

Interpretation of completeness checks: the 6 rows with blank post date and missing content category are collection targets, not real evidence rows. The larger date-availability issue is platform visibility, not blank CSV fields.

## Comments And Reviews CSV Audit

File: `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv`

### Total Rows

| Metric | Count |
|---|---:|
| Total rows | 1,411 |
| Real marketplace review rows | 1,061 |
| Real social comment rows | 334 |
| Marketplace metadata rows | 8 |
| Collection target rows | 8 |

### Count By Record Type

| Record Type | Rows |
|---|---:|
| `marketplace_review` | 1,061 |
| `social_comment` | 334 |
| `marketplace_metadata` | 8 |
| `collection_target` | 8 |

### Count By Platform

| Platform | Rows |
|---|---:|
| Shopee | 750 |
| Tokopedia | 319 |
| Instagram | 254 |
| TikTok | 84 |
| Marketplace | 4 |

Note: Tokopedia includes 311 real review rows plus 8 metadata rows. Instagram includes 250 real comment rows plus 4 collection target rows. `Marketplace` rows are collection targets only.

### Count By Brand

| Brand | Rows |
|---|---:|
| The Body Shop Indonesia | 528 |
| Sensatia Botanicals | 458 |
| Utama Spice | 411 |
| BHOB | 14 |

### Count By Platform And Brand

| Platform | Brand | Rows |
|---|---|---:|
| Shopee | Sensatia Botanicals | 250 |
| Shopee | Utama Spice | 250 |
| Shopee | The Body Shop Indonesia | 250 |
| Instagram | The Body Shop Indonesia | 134 |
| Tokopedia | Sensatia Botanicals | 109 |
| Tokopedia | Utama Spice | 102 |
| Tokopedia | The Body Shop Indonesia | 102 |
| Instagram | Sensatia Botanicals | 81 |
| TikTok | The Body Shop Indonesia | 41 |
| Instagram | Utama Spice | 37 |
| TikTok | Utama Spice | 21 |
| TikTok | Sensatia Botanicals | 17 |
| Tokopedia | BHOB | 6 |
| TikTok | BHOB | 5 |
| Instagram | BHOB | 2 |
| Marketplace | BHOB | 1 |
| Marketplace | Sensatia Botanicals | 1 |
| Marketplace | Utama Spice | 1 |
| Marketplace | The Body Shop Indonesia | 1 |

Real comments/reviews only, excluding metadata and collection targets:

| Evidence Type | Platform | Brand | Real Rows |
|---|---|---|---:|
| Marketplace review | Shopee | Sensatia Botanicals | 250 |
| Marketplace review | Shopee | Utama Spice | 250 |
| Marketplace review | Shopee | The Body Shop Indonesia | 250 |
| Social comment | Instagram | The Body Shop Indonesia | 133 |
| Marketplace review | Tokopedia | Sensatia Botanicals | 107 |
| Marketplace review | Tokopedia | Utama Spice | 100 |
| Marketplace review | Tokopedia | The Body Shop Indonesia | 100 |
| Social comment | Instagram | Sensatia Botanicals | 80 |
| Social comment | TikTok | The Body Shop Indonesia | 41 |
| Social comment | Instagram | Utama Spice | 36 |
| Social comment | TikTok | Utama Spice | 21 |
| Social comment | TikTok | Sensatia Botanicals | 17 |
| Social comment | TikTok | BHOB | 5 |
| Marketplace review | Tokopedia | BHOB | 4 |
| Social comment | Instagram | BHOB | 1 |

### Count By Primary Theme

| Primary Theme | Rows |
|---|---:|
| `shipping_packaging` | 571 |
| `general_reaction` | 302 |
| `effectiveness` | 148 |
| `sensory_language` | 82 |
| `repeat_purchase` | 66 |
| `purchase_or_info_request` | 27 |
| `authenticity_perception` | 20 |
| `emotional_language` | 18 |
| `seller_responsiveness` | 16 |
| `first_trial_uncertainty` | 13 |
| `first_trial` | 11 |
| `scent` | 11 |
| `general_marketplace_feedback` | 11 |
| `safety_skin_sensitivity` | 9 |
| `marketplace_social_proof` | 8 |
| `collection_target` | 8 |
| `ingredient_trust` | 8 |
| `price_value` | 7 |
| `neutral_delivery_confirmation` | 6 |
| `social_proof_language` | 5 |
| `shipping_speed` | 5 |
| `trust_safety_or_suitability_question` | 5 |
| `product_fit` | 4 |
| `purchase_intent` | 3 |
| `sustainability_signal` | 3 |
| `skin_type_specificity` | 3 |
| `brand_affinity` | 3 |
| `original_product_trust` | 3 |
| `brand_trust` | 2 |
| `hair_care` | 2 |
| `expiry_trust` | 2 |
| `product_quality` | 2 |
| `long_term_use` | 2 |
| `expiry_date_trust` | 2 |
| `seller_service_issue` | 1 |
| `premium_retail_discovery` | 1 |
| `travel_context` | 1 |
| `pregnancy_breastfeeding` | 1 |
| `packaging_design` | 1 |
| `promotion_bonus` | 1 |
| `soapless_expectation` | 1 |
| `family_use` | 1 |
| `offline_trial` | 1 |
| `gifting` | 1 |
| `cross_variant_trial` | 1 |
| `sensitive_skin` | 1 |
| `texture_feel` | 1 |
| `skin_care` | 1 |
| `bonus_gift` | 1 |
| `quality_perception` | 1 |
| `size_expectation` | 1 |
| `low_information_text` | 1 |
| `acne_care` | 1 |
| `pregnancy_safety` | 1 |
| `product_change` | 1 |
| `retail_store_availability` | 1 |
| `gift_bundle_value` | 1 |

### Count By Sentiment

| Sentiment | Rows |
|---|---:|
| `positive` | 731 |
| `neutral` | 352 |
| `mixed` | 253 |
| `positive_uncertain` | 56 |
| `positive_summary` | 8 |
| blank | 8 |
| `negative` | 3 |

Blank sentiment rows are collection targets, not real evidence.

### Comments And Reviews Completeness Checks

| Check | Count |
|---|---:|
| Rows with missing `text` | 0 |
| Rows with truncated text | 59 |
| Rows with missing `source_url` | 0 |
| Rows with missing `source_post_url` | 1,077 |
| Rows with missing `product_url` | 350 |
| Rows with all three URL fields missing (`source_url`, `source_post_url`, `product_url`) | 0 |
| Rows with missing context URL for their record type | 8 |
| Rows with missing `interpretation_notes` | 0 |

Interpretation of URL checks: missing `source_post_url` is expected for marketplace rows, and missing `product_url` is expected for social comments and some target rows. No row is missing all source/context URL fields. The 8 record-type contextual URL issues are metadata/target-style rows, not real comment/review evidence.

## Brand Representation QC

### Real Social Post Representation

| Brand | Real Social Post Rows |
|---|---:|
| Sensatia Botanicals | 150 |
| The Body Shop Indonesia | 146 |
| BHOB | 127 |
| Utama Spice | 124 |

Social-post representation is sufficient for all four brands, though BHOB has fewer TikTok rows than the competitor accounts.

### Real Comment And Review Representation

| Brand | Real Comment/Review Rows |
|---|---:|
| The Body Shop Indonesia | 524 |
| Sensatia Botanicals | 454 |
| Utama Spice | 407 |
| BHOB | 10 |

Competitor comment/review representation is strong. BHOB remains materially underrepresented in customer-generated text.

### BHOB Underrepresentation Detail

| Source | BHOB Real Rows |
|---|---:|
| Instagram social comments | 1 |
| TikTok social comments | 5 |
| Tokopedia marketplace reviews | 4 |
| Shopee marketplace reviews | 0 |
| Total customer-generated comment/review rows | 10 |

BHOB is sufficiently represented for owned post/content analysis, but not for robust customer-language analysis. The absence of valid BHOB Shopee review rows should remain visible as a proof-density limitation.

## Evidence Limitations Remaining

- Instagram and TikTok post dates are often unavailable: 430 social-post rows have unavailable or not-collected date/date-quality coverage.
- TikTok post views were captured where visible, but TikTok likes were not available at the post level in the collected evidence.
- Instagram post likes/views were not visible at the post level in the collected evidence.
- Tokopedia contains 59 truncated marketplace review snippets.
- BHOB customer-generated evidence is very sparse compared with competitors.
- Marketplace review evidence is competitor-rich, while BHOB marketplace proof density remains low.
- Platform counts include some metadata and target rows; analysis should filter to real evidence rows when deriving themes.

## Readiness Gate

| Gate | Status | Notes |
|---|---|---|
| Aggregate customer profiling | Ready | Use all real evidence rows; avoid over-weighting BHOB-specific comment/review language. |
| Marketplace/customer needs synthesis | Ready | Strong competitor review corpus exists across Tokopedia and Shopee. |
| BHOB-specific customer-language synthesis | Limited readiness | Only 10 BHOB real comment/review rows; treat as directional and low-sample. |
| Strategic recommendations | Not started in this audit | This report is QC only and does not make recommendations. |

## Audit Conclusion

The canonical datasets and workbook copies are internally consistent and ready for synthesis work. TikTok and Shopee evidence were actually added and are present in the canonical files. The main quality caveat is not dataset integrity; it is evidence distribution: competitor customer evidence is robust, while BHOB customer-generated evidence remains thin, especially in marketplace reviews.
