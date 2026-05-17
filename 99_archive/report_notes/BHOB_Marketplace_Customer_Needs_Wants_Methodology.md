# BHOB Marketplace and Customer Needs/Wants Methodology

Date: 2026-05-17

## Purpose

This companion note documents the methods used for Report 2: Marketplace and Customers' Needs/Wants Mapping. The report is an aggregate, anonymized, evidence-based synthesis of public digital marketplace, social content, and comment/review evidence. It prepares later STP and strategy work, but it does not create a final strategy or implementation roadmap.

## Canonical Data Sources

- `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv`
- `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv`
- Context reports in `01_outputs/reports/` were used only to validate collection limitations and evidence interpretation.

## Inclusion and Exclusion Rules

- Included as real evidence: `social_post`, `social_comment`, and `marketplace_review` rows.
- Customer-language analysis uses `social_comment` and `marketplace_review` rows only.
- Brand communication/content-supply analysis uses `social_post` rows.
- `collection_target` rows are excluded from evidence counts, customer-language analysis, sentiment analysis, needs/wants mapping, and market gap assessment.
- `marketplace_metadata` rows are excluded from customer-language evidence and used only as proof-density context for rating/review/sold-volume comparisons.

## Evidence Counts

| Evidence Type | Rows |
|---|---:|
| Social posts | 547 |
| Marketplace reviews | 1061 |
| Social comments | 334 |
| Marketplace metadata rows, context only | 8 |
| Collection target rows, excluded | 14 |

## Engagement Metric Treatment

Instagram post-level engagement metrics were not visible in the canonical evidence. TikTok views were parsed only where valid numeric values were available. Views are interpreted as visibility/attention, not conversion or preference. Likes, saves, comments, and shares are unavailable for post-level ranking in the canonical social-post data.

## Needs/Wants Mapping

Needs/wants are derived from recurring signals in themes, trust signals, purchase signals, complaint types, social comment themes, social post categories, trust-signal-used fields, and customer-language tokens. Each need/want is retained only if it appears in the sampled evidence.

## Confidence Rubric

- High confidence: supported by many rows, multiple platforms, and/or repeated across brands.
- Medium confidence: supported by one strong platform or repeated examples, but not universally.
- Low confidence: based on limited rows, uneven brand coverage, missing metrics, or exploratory interpretation.

## Privacy Boundary

- No individual OSINT was performed.
- No individual user profiles were inspected.
- No individual customer handles are included in report outputs.
- No sensitive attributes are inferred.
- No identities are linked across platforms.
