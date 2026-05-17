# BHOB TikTok Collection Summary

Date: 2026-05-16

## Scope

Focused TikTok evidence collection covered four public brand accounts:

| Brand | Account | Post Rows | Comment Rows |
|---|---|---:|---:|
| BHOB | `bumiherbsoditibali` | 40 | 5 |
| Sensatia Botanicals | `sensatiabotanicals` | 60 | 17 |
| Utama Spice | `utamaspice` | 60 | 21 |
| The Body Shop Indonesia | `thebodyshopindo` | 60 | 41 |
| Total |  | 220 | 84 |

## Access Notes

- Collection used normal browser-rendered public TikTok UI through the Chrome CDP bridge, following the Instagram visible-DOM collection pattern.
- Direct unauthenticated fetches returned loading/wait pages and were not used for structured evidence.
- Public profile grids were accessible for all four accounts.
- Each collected TikTok post URL was checked for visible public comments.
- Comment rows were added only when explicit TikTok `comment-level-1` text was visible in the rendered comments panel.
- Posts with visible comment counts but no rendered comment body were skipped rather than inferred.
- No passwords, cookies, storage state, private APIs, hidden endpoints, private content or bypass techniques were requested, stored or used.

## Coverage

- TikTok post dates were not consistently visible in the profile-grid evidence, so many post rows keep `post_date=not visible` and `date_quality=not_visible`.
- Visible comment dates were recorded when rendered as month-day or relative labels.
- BHOB had fewer visible comments than competitors, matching its lower public TikTok engagement density.

## Content Formats

Top coded TikTok formats across 220 posts:

| Format | Rows |
|---|---:|
| Short-form product or lifestyle video | 77 |
| Promotion-led short video | 52 |
| Tutorial or routine demonstration | 39 |
| Trend or POV-led video | 24 |
| Values or impact story | 17 |
| Event or launch recap | 11 |

Top hook styles:

| Hook Style | Rows |
|---|---:|
| Deal or urgency hook | 52 |
| Ingredient or safety claim hook | 47 |
| How-to or routine hook | 39 |
| Caption-led or visual-first opening | 30 |
| TikTok-native narrative or problem hook | 24 |
| Values-led proof hook | 17 |
| Newness or scene-setting hook | 11 |

## Engagement Patterns

- The Body Shop generated the most visible TikTok comments in this sample, especially around nostalgia, product availability, restock requests, store/warehouse questions and cruelty-free trust language.
- Sensatia comments included availability/location questions, refill/packaging questions and discount clarification.
- Utama Spice comments were lower volume but included reactions to sustainability/people/earth storytelling and product-led posts.
- BHOB comments were sparse and mostly general reaction or wellness affirmation, with limited purchase-intent language.

## Comment Themes

Visible TikTok comment rows coded by primary theme:

| Theme | Rows |
|---|---:|
| General reaction | 69 |
| Purchase or information request | 10 |
| Trust, safety or suitability question | 5 |

Sentiment coding:

| Sentiment | Rows |
|---|---:|
| Neutral | 60 |
| Positive | 14 |
| Mixed | 10 |

Purchase-stage coding:

| Stage | Rows |
|---|---:|
| Awareness | 69 |
| Consideration | 15 |

## Strategic Read

TikTok is strategically relevant for BHOB as a discovery and proof-framing channel, but not as a direct copy-and-paste retail promotion channel. The strongest transferable patterns are quiet routine demos, ingredient/safety proof, sensory product education and Bali-rooted wellness storytelling.

Styles BHOB should adapt:

- Short ritual demos that show how a product fits into a calm daily routine.
- Ingredient-benefit videos that avoid overclaiming and connect the ingredient to a clear use case.
- Sustainability or sourcing proof with concrete details, not vague values language.
- Product-question responses that convert common comments into simple educational videos.

Styles BHOB should avoid or use sparingly:

- High-frequency discount urgency as the main TikTok identity.
- Noisy trend formats that dilute BHOB's quiet Bali-rooted positioning.
- Broad health claims without visible proof, certification or careful wording.
- Generic product montages with no hook, use case or trust cue.

## Dataset Locations

- TikTok post rows are appended to `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv`.
- TikTok comment rows are appended to `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv`.
- Browser collection artifacts are retained in `05_intermediate_evidence/tiktok_visible/`.
- Both workbook copies are synced with the canonical CSVs.
