# BHOB Phase 2 Collection Summary

Phase: 2/3 evidence collection  
Project: BHOB strategic web scraping and digital market observation  
Date: 2026-05-15  
Updated: 2026-05-16

## Status

This is an evidence collection checkpoint, not final strategy output. The current dataset now meets the marketplace, Instagram, focused TikTok triangulation and Shopee competitor-review gates for evidence-based synthesis. Final recommendations should still keep BHOB's public review scarcity and TikTok post-date visibility limits explicit.

## Primary Scope

| Brand | Role | Status |
|---|---|---|
| BHOB | Client baseline | Active |
| Sensatia Botanicals | Competitor | Active |
| Utama Spice | Competitor | Active |
| The Body Shop Indonesia | Competitor | Active |

From This Island has been removed from the primary benchmark scope unless the user explicitly re-adds it later.

## Evidence Counts So Far

| Evidence Type | Current Count | Target Before Synthesis | Status |
|---|---:|---:|---|
| Official website ecosystem observations | 4 brands | 4 brands | Sufficient for ecosystem mapping |
| Tokopedia shop/review-summary metadata pages fetched | 8 pages | 8 priority pages | Sufficient for shop/review-summary metadata |
| Tokopedia product-level review pages sampled | 36 pages | Public accessible pages as available | Sufficient for expanded marketplace review-language coding |
| Shopee public product URLs collected | 213 product URLs | Public accessible pages as available | Sufficient for competitor marketplace triangulation |
| Shopee product URLs with valid review rows | 107 product URLs | Public accessible rows as available | Strong competitor evidence; BHOB remains unavailable |
| Tokopedia metadata rows seeded | 8 rows | N/A | Metadata only, not review text |
| Instagram post collection target rows | 6 account-level targets | 300-400 coded posts | Retained as collection targets only |
| Actual coded Instagram/TikTok post rows | 547 rows | 300-400 coded posts | Sufficient |
| Instagram comment collection target rows | 4 brand-level targets | 200-250 coded comments | Retained as collection targets only |
| Actual coded Instagram/TikTok comment rows | 334 rows | 200-250 coded comments | Sufficient |
| Marketplace review collection target rows | 4 brand-level targets | 300+ preferred for stronger competitor comparison | Target rows retained; competitor product-level sample expanded |
| Actual coded individual marketplace review rows | 1,061 rows | 300+ preferred | Expanded marketplace threshold met for competitors; BHOB remains scarce |
| Actual coded comments/reviews total | 1,395 rows | 300+ marketplace reviews plus 200-250 social comments | Marketplace and social-comment thresholds met |

## TikTok Rows Added

The dataset now includes 220 coded TikTok `social_post` rows and 84 visible public TikTok `social_comment` rows collected through normal browser-rendered public UI via the CDP bridge. Comment rows were appended only when explicit TikTok `comment-level-1` public comment text was visible; posts with no visible comment bodies were checked and skipped rather than inferred.

| Account | TikTok Post Rows | TikTok Comment Rows |
|---|---:|---:|
| `bumiherbsoditibali` | 40 | 5 |
| `sensatiabotanicals` | 60 | 17 |
| `utamaspice` | 60 | 21 |
| `thebodyshopindo` | 60 | 41 |

## Tokopedia Metadata Captured

| Brand | Product Page Metadata | Review Page Metadata | Evidence Strength |
|---|---|---|---|
| BHOB | Rating 5.0 (29 shown), 211 sold | 29 ratings, 6 reviews, 100% buyer satisfaction | Shop-level metadata only |
| Sensatia Botanicals | Rating 5.0 (105.5k shown), 360k sold | 105592 ratings, 20812 reviews, 99% buyer satisfaction | Shop-level metadata only |
| Utama Spice | Rating 4.9 (10.3k shown), 43k sold | 10320 ratings, 2442 reviews, 98% buyer satisfaction | Shop-level metadata only |
| The Body Shop Indonesia | Rating 4.9 (279.2k shown), 881k sold | 279211 ratings, 49655 reviews, 98% buyer satisfaction | Shop-level metadata only |

These rows are stored in `BHOB_raw_comments_reviews_template.csv` as `marketplace_metadata`. They must not be treated as individual review sentiment or customer language.

## Tokopedia Review Rows Added

The dataset now includes 311 coded `marketplace_review` rows from public Tokopedia product-level review pages. Usernames were not stored. Relative review dates, visible review text, product summary rating, date quality, text completeness, public source URL, behavioral themes, sentiment, purchase stage, observed facts and interpretation notes were captured.

| Brand | Review Rows | Public Product Review Pages Sampled | Full Visible Text | Truncated Snippets |
|---|---:|---:|---:|---:|
| BHOB | 4 | 4 | 4 | 0 |
| Sensatia Botanicals | 107 | 11 | 85 | 22 |
| Utama Spice | 100 | 11 | 85 | 15 |
| The Body Shop Indonesia | 100 | 10 | 78 | 22 |

## Shopee Review Rows Added

The dataset now includes 750 valid coded Shopee `marketplace_review` rows from public browser-rendered product-review panels. Collection used normal Chrome UI through the CDP bridge after manual Shopee verification. Rows were appended only from visible buyer-review text; product rating counts, seller responses, product specifications, footer/recommendation text and media/user fragments were not retained as review evidence.

| Brand | Product URLs Collected | Valid Review Rows | Product URLs With Valid Rows |
|---|---:|---:|---:|
| BHOB | 22 | 0 | 0 |
| Sensatia Botanicals | 41 | 250 | 37 |
| Utama Spice | 70 | 250 | 42 |
| The Body Shop Indonesia | 80 | 250 | 28 |
| Total | 213 | 750 | 107 |

All final Shopee review rows have `date_quality=exact_visible`. Final Shopee duplicate signatures detected after cleanup: 0.

## Access Limitations

| Source | Result | Collection Decision |
|---|---|---|
| Instagram | Direct fetch exposed generic/base page content, but browser-assisted public collection through a manually authenticated Chrome session exposed visible post/comment UI | Use only public browser-rendered evidence; do not use credentials, cookies, storage exports, hidden endpoints, rate-limit bypassing or private content |
| TikTok | Direct fetch exposed loading/wait page, but browser-rendered public profile/video pages exposed profile-grid videos, visible metrics and some public comment bodies | Use only browser-rendered public evidence; do not infer comments when the comments panel is empty or not rendered |
| Tokopedia | Public shop/review-summary metadata and product-level review snippets were visible; pagination/full expanded text is not always exposed in static fetch | Use Tokopedia as primary marketplace evidence source; code only visible text and flag truncated snippets |
| Shopee | Initial `Verify to Continue` was completed manually; public shop/product pages then loaded, but product-grid hydration was intermittent and BHOB exposed no valid visible buyer-review rows | Use only normal browser-rendered public evidence; do not bypass CAPTCHA or infer hidden review text |

## Seeded Collection Targets

The raw templates now include target rows so collection can proceed without guessing scope.

| File | Seeded Rows | Purpose |
|---|---:|---|
| `BHOB_raw_social_posts_template.csv` | 553 | 6 Instagram target rows, 327 coded Instagram `social_post` rows and 220 coded TikTok `social_post` rows |
| `BHOB_raw_comments_reviews_template.csv` | 1,411 | 8 Tokopedia metadata rows, 8 target rows, 311 coded Tokopedia review rows, 750 coded Shopee review rows, 250 coded Instagram `social_comment` rows and 84 coded TikTok `social_comment` rows |

## Early Evidence Signals

These are evidence-backed signals from marketplace reviews plus browser-visible Instagram and TikTok posts/comments. They are still observational, not causal.

| Signal | Evidence Base | Current Read |
|---|---|---|
| Marketplace scale gap is large | Tokopedia metadata plus Shopee review availability | Sensatia, Utama Spice and The Body Shop have much larger visible review/sold volume than BHOB, so BHOB needs stronger digital proof translation before expecting marketplace trust parity. |
| BHOB has high rating but low public marketplace volume | Tokopedia metadata and Shopee public check | The challenge appears less about visible satisfaction and more about low digital transaction/review density; Shopee added 0 valid BHOB buyer-review rows. |
| Competitor review language is rich in trust triggers | 1,061 marketplace review rows | Recurring patterns include safe packaging, effectiveness, repeat purchase, sensory language, sensitive-skin fit, seller responsiveness, original/authentic product cues, expiry-date trust, and premium/price resistance. |
| BHOB review-language base remains thin | 4 BHOB marketplace review rows | BHOB has positive but sparse review language around online availability, household affection, bundle value and sensory wellness; it lacks competitor-level review density. |
| Safety and trust proof remain high-value hypotheses | Website ecosystem, marketplace reviews and Instagram post/comment coding | BPOM, halal, certified SKUs, farmer sourcing and institutional credibility should be prioritized carefully because visible social comments skew more toward general reactions and information requests than deep trust proof. |
| High-noise promo playbooks remain risky | The Body Shop ecosystem comparison | The Body Shop is useful for Indonesian engagement mechanics, but its campaign-heavy retail style should not be copied directly without evidence that BHOB's audience tolerates it. |
| TikTok appears relevant but format fit matters | 220 TikTok posts and 84 visible TikTok comments | TikTok surfaces product questions, restock/channel requests, ingredient/safety trust language and low-friction reactions. BHOB should adapt quiet ritual demos, ingredient proof and Bali-rooted education rather than copying noisy retail promotion. |

## Remaining Collection Work

| Priority | Task | Minimum Sample |
|---|---|---:|
| P1 | Code Instagram post-level evidence across BHOB, Sensatia, Utama Spice and The Body Shop Indonesia | Met with 327 posts |
| P1 | Code visible comment themes from selected posts | Met with 250 comments |
| P1 | Continue coding individual marketplace review text where public and accessible, especially BHOB if more product reviews appear | Competitor target met with 1,061 total reviews; BHOB still scarce |
| P2 | Add TikTok hook/comment evidence via browser-assisted observation | Met with 220 videos and 84 visible comments |
| P2 | Add Shopee review evidence only where public and accessible without login/CAPTCHA bypass | Met with 750 valid competitor rows; BHOB still 0 Shopee rows |

## Synthesis Gate

Do not move into final strategic recommendations until at least the following are present:

| Gate | Required |
|---|---|
| Social post benchmark | 300-400 categorized posts total |
| Comment coding | 200-250 coded comments minimum |
| Marketplace review coding | 300+ coded individual reviews preferred, or documented access/volume limitation |
| Source integrity | All rows label observed facts separately from interpretation |

Current gate status: marketplace review coding, Instagram social-post benchmark, TikTok triangulation, Shopee competitor triangulation and visible social-comment coding are met. BHOB review scarcity remains documented as a digital proof-density limitation.
