# BHOB Indonesian Customer Profiling Methodology

Date: 2026-05-16

## Purpose

This companion note documents the methods used for Report 1: Indonesian Customer Profiling. It is a quality and reproducibility appendix, not a strategic recommendation document. The analysis is designed to describe recurring aggregate patterns in public digital evidence, not to identify individuals or claim statistical representativeness.

## Canonical Data Sources

- `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv`
- `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv`

## Inclusion Rules

- Included as real evidence: `social_post`, `social_comment`, and `marketplace_review` rows.
- Customer-language analysis uses `social_comment` and `marketplace_review` rows only.
- Brand-post/content-affinity analysis uses `social_post` captions separately from customer-language evidence.
- `collection_target` rows are excluded from evidence counts, language analysis, sentiment analysis, clustering, and persona interpretation.
- `marketplace_metadata` rows are excluded from customer-language analysis, sentiment analysis, clustering, and persona interpretation.
- Marketplace metadata is used only as proof-density context, such as evidence that a product listing existed or had visible review/rating context.

## Row Counts Used

| Evidence Type | Rows |
|---|---:|
| Real social posts | 547 |
| Real marketplace reviews | 1061 |
| Real social comments | 334 |
| Metadata rows | 8 |
| Collection target rows | 14 |

## Sentiment Method

Existing sentiment labels were used as the primary source. Labels were normalized into five categories: `positive`, `positive_uncertain`, `neutral`, `mixed`, and `negative`. Missing real-evidence sentiment labels, if any, are filled using a deterministic rule based on visible text, theme fields and complaint fields. The fill rule is deliberately conservative: complaint cues such as damage, leakage, late delivery, mismatch, or disappointment produce `mixed`; clearly favorable terms such as bagus, mantap, suka, puas, recommended, cepat, aman, cocok, or love produce `positive`; otherwise the row is treated as `neutral`.

Numeric sentiment scores are assigned only for descriptive distribution charts. They are not used as psychological measurements or as claims about the whole market.

| Normalized Sentiment | Score |
|---|---:|
| positive | 1.00 |
| positive_uncertain | 0.55 |
| neutral | 0.00 |
| mixed | -0.35 |
| negative | -1.00 |

## Theme Method

The analysis uses existing coded fields: `primary_theme`, `secondary_theme`, `themes`, `trust_signal`, `purchase_signal`, `emotional_signal`, and `complaint_type`. Multi-label fields are split on semicolons and counted as row-level theme signals. Display labels in the report convert raw labels such as `shipping_packaging` and `safety_skin_sensitivity` into readable terms such as Shipping & Packaging and Safety / Skin Sensitivity.

## Language Method

Customer language analysis uses the `text` field from `social_comment` and `marketplace_review` rows only. The text is mixed Indonesian/English and includes marketplace shorthand. The preprocessing is intentionally simple and reproducible:

- lowercase alphabetic tokens only,
- removal of very short tokens,
- removal of common Indonesian and English stopwords,
- removal of platform/brand boilerplate terms where they do not add customer meaning,
- preservation of category-relevant terms such as `cocok`, `wangi`, `aman`, `ori`, `original`, `BPOM`, `halal`, `natural`, `herbal`, `repeat`, `promo`, `diskon`, `murah`, and `mahal`.

The method preserves Indonesian category language because terms such as cocok, wangi, aman, and ori carry distinct purchase meanings that should not be translated away during analysis.

## Clustering Method

Clustering is applied to customer-language evidence rows only. Features combine:

- TF-IDF vectors from review/comment text and product/post titles,
- categorical features for platform, record type, brand, normalized sentiment, and primary theme,
- coded theme/trust/purchase/complaint terms appended as interpretable feature tokens.

TF-IDF uses up to 1,400 unigram/bigram features with a minimum document frequency of 2. Categorical features are one-hot encoded, horizontally stacked with text features, and normalized before KMeans.

KMeans is evaluated from k=3 to k=10 using inertia and silhouette score. The elbow curve is used to inspect diminishing returns in inertia, while silhouette score is used as a directional measure of cluster separation. The selected k is 7, chosen from the 5-8 range based on the best silhouette result in that range and analyst interpretability. The selected silhouette score is 0.183, which should be treated as modest rather than strong separation.

The report preserves k=7 as the technical clustering result, then translates clusters into strategically readable archetypes. These archetypes are interpretive customer-pattern summaries, not statistically validated demographic segments.

The cluster assignment export intentionally excludes raw text to avoid individual-level profiling.

## Ethics Boundary

- No individual OSINT was performed.
- No individual user profiles were inspected.
- No usernames are included in the report outputs.
- No sensitive personal attributes are inferred.
- Archetypes are aggregate and pattern-based, not user dossiers.

## Limitations

- The dataset is public-platform evidence, not a statistically representative survey.
- Competitor customer-generated evidence is much richer than BHOB customer-generated evidence.
- Instagram and TikTok post-date and engagement visibility are limited.
- Tokopedia includes some truncated review snippets.
- Clustering is interpretive and should support, not replace, analyst judgment.
