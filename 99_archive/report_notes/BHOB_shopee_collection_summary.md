# BHOB Shopee Collection Summary

Date: 2026-05-16

## Scope

Shopee evidence collection covered four public official-shop pages:

| Brand | Shopee Account | Product URLs Collected | Valid Review Rows | Product URLs With Valid Rows |
|---|---|---:|---:|---:|
| BHOB | `bumiherbs.oditibali` | 22 | 0 | 0 |
| Sensatia Botanicals | `sensatiabotanicals` | 41 | 250 | 37 |
| Utama Spice | `utamaspiceofficial` | 70 | 250 | 42 |
| The Body Shop Indonesia | `thebodyshopofficial` | 80 | 250 | 28 |
| Total |  | 213 | 750 | 107 |

Rows are stored in `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv` as `record_type=marketplace_review`, `platform=Shopee`.

## Access Notes

- Collection used normal browser-rendered public Shopee UI through the Chrome CDP bridge.
- Initial Shopee access showed `Verify to Continue`; verification was completed manually in ordinary Chrome before public shop pages were observed.
- No passwords, cookies, storage state, private APIs, hidden endpoints, orders, cart, chat, account profile pages, private content or CAPTCHA bypass techniques were requested, stored or used.
- Product grids hydrated intermittently. When default shop grids stayed empty, public visible collection tabs were used to collect product links.
- Review rows were appended only when explicit visible buyer-review text was rendered. Product rating counts without visible review text were not inferred.

## Data Quality

- Final Shopee rows after cleanup: 750.
- Shopee duplicate signatures detected: 0.
- Suspicious product-specification, seller-response-only, footer/recommendation and media-only fragments detected after final cleanup: 0.
- Date quality: all 750 final Shopee rows have exact visible timestamps.
- Buyer usernames were intentionally not stored; cleanup removed masked username-only rows and media-duration/user fragments.

## Collection Notes By Brand

| Brand | Collection Result | Evidence Read |
|---|---|---|
| BHOB | Official shop and 22 public product links loaded, but no valid visible buyer-review rows remained after parser cleanup. | Shopee does not improve BHOB's public review proof density versus Tokopedia. |
| Sensatia Botanicals | Strong public Shopee review availability; capped at 250 valid rows. | Rich competitor proof around safety, sensory experience, effectiveness, repeat purchase and packaging. |
| Utama Spice | Default shop grid was intermittent, but visible public collection tabs exposed product links; capped at 250 valid rows. | Strong competitor proof around natural-use cases, sensory/aroma language, packaging and post-purchase satisfaction. |
| The Body Shop Indonesia | Public product discovery and reviews were accessible after using saved product URLs; capped at 250 valid rows. | Strong competitor proof around packaging, product efficacy, sensory appeal, price/promo and repeat purchase. |

## Top Shopee Review Themes

| Theme | Rows |
|---|---:|
| Sensory language | 525 |
| Safety, skin sensitivity or suitability | 508 |
| Shipping and packaging | 496 |
| Trust reassurance | 355 |
| Product effectiveness | 353 |
| Emotional language | 345 |
| Post-purchase satisfaction | 328 |
| Repeat purchase | 218 |
| Price or promo value | 170 |
| Late-delivery complaint language | 147 |
| Seller responsiveness | 136 |
| Product suitability | 131 |

Sentiment coding across final Shopee rows: 391 positive, 164 neutral and 195 mixed.

## Difference From Tokopedia

Shopee improved competitor review depth substantially, adding 750 competitor rows on top of 311 Tokopedia rows. Shopee also exposed exact timestamps consistently, while Tokopedia included a mix of full visible text and truncated snippets.

Shopee did not improve BHOB's own review base. BHOB still has only 4 valid marketplace review rows from Tokopedia and 0 valid Shopee review rows after cleanup. Treat this as a digital proof-density finding, not a collection failure.

## Analysis Use

Use Shopee as strong supplementary marketplace evidence for competitor customer needs and review-language patterns. For BHOB, use Shopee primarily as absence-of-proof evidence: the public official shop exists, but visible buyer-review density is too low to support strong marketplace trust claims yet.
