# BHOB Marketplace Review Expansion Notes

Date: 2026-05-15

## Scope

This expansion note documents the Tokopedia product-level review pass. No credentials, private content, CAPTCHA bypassing, anti-bot circumvention, hidden API calls, GraphQL calls, or forced access were used. Usernames were not stored.

A later Shopee visible-DOM pass added 750 valid competitor review rows. See `01_outputs/reports/BHOB_shopee_collection_summary.md` for Shopee-specific access notes, cleanup notes and counts.

## Tokopedia Marketplace Evidence Count

| Brand | Marketplace Review Rows | Public Product Review Pages Sampled | Full Visible Text | Truncated Snippets |
|---|---:|---:|---:|---:|
| BHOB | 4 | 4 | 4 | 0 |
| Sensatia Botanicals | 107 | 11 | 85 | 22 |
| Utama Spice | 100 | 11 | 85 | 15 |
| The Body Shop Indonesia | 100 | 10 | 78 | 22 |
| Total | 311 | 36 | 252 | 59 |

Total non-evidence rows still present in `BHOB_raw_comments_reviews_template.csv`: 16 rows, consisting of 8 `marketplace_metadata` rows and 8 `collection_target` rows.

Current combined marketplace review evidence after the later Shopee pass: 1,061 real review rows, consisting of 311 Tokopedia rows and 750 Shopee rows.

## Product-Level Counts

| Brand | Product | Rows |
|---|---|---:|
| BHOB | Marsh & Mugs 3-in-1 Herbal Wash 250 ml | 1 |
| BHOB | ROSSELA 120gr Handmade Scrub Bar Soap | 1 |
| BHOB | HEART HEALTH DUO bundle | 1 |
| BHOB | TURQUOISE Herbal Infusion | 1 |
| Sensatia Botanicals | Cica & Mugwort Facial Cleanser | 7 |
| Sensatia Botanicals | Unscented Soapless Facial Cleanser | 10 |
| Sensatia Botanicals | Green Tea & Tamarind Facial Cleanser | 10 |
| Sensatia Botanicals | Tea Tree & Lemon Facial Toner | 10 |
| Sensatia Botanicals | Calming Body Lotion | 10 |
| Sensatia Botanicals | Original Soapless Facial Cleanser | 10 |
| Sensatia Botanicals | Seastem Marine Essence | 10 |
| Sensatia Botanicals | Hydrating Body Wash | 10 |
| Sensatia Botanicals | Pouty Lips Sugar Lip Scrub | 10 |
| Sensatia Botanicals | Hydrating Body Lotion | 10 |
| Sensatia Botanicals | Sandalwood Dream Facial Toner | 10 |
| Utama Spice | Hydrobotanic Face Cream 30 ml | 10 |
| Utama Spice | Begone Bug 100 ml | 10 |
| Utama Spice | Virgin Coconut Oil 100ml | 10 |
| Utama Spice | Mint Essential Oil 10ml | 10 |
| Utama Spice | Argan Oil 30ml | 10 |
| Utama Spice | Begone Bug 230ml Aluminium | 10 |
| Utama Spice | Lavender Essential Oil 10 ml | 10 |
| Utama Spice | Face Serum 30ml | 10 |
| Utama Spice | Peppermint Lip Balm 5 gr | 9 |
| Utama Spice | Castor Oil 60 ml | 10 |
| Utama Spice | Pillow Spray 100 ml | 1 |
| The Body Shop Indonesia | Tea Tree Skin Clearing Facial Wash 250ml | 10 |
| The Body Shop Indonesia | Aloe Roll On Deodorant 50ml | 10 |
| The Body Shop Indonesia | Ginger Anti Dandruff Shampoo 400ml | 10 |
| The Body Shop Indonesia | Black Musk Body Mist | 10 |
| The Body Shop Indonesia | Vanilla Body Mist | 10 |
| The Body Shop Indonesia | Guarana & Coffee Energising Cleanser | 10 |
| The Body Shop Indonesia | Tea Tree Oil 10ml | 10 |
| The Body Shop Indonesia | White Musk Deodorant Roll-On 50ml | 10 |
| The Body Shop Indonesia | Tea Tree Face Wash 60ml | 10 |
| The Body Shop Indonesia | Mango Body Mist | 10 |

## Inaccessible Or Non-Usable Pages

BHOB product review URLs returning 404 during public fetch:

| URL | Result |
|---|---|
| `https://www.tokopedia.com/bhob/chai-series-serenity-and-power-chai-bundle-herbal-infusion-in-bags-1732380164009265016/review` | 404 |
| `https://www.tokopedia.com/bhob/marsh-mugs-3-in-1-herbal-wash-100-ml-sabun-alami-untuk-seluruh-keluarga-1732292409551193976/review` | 404 |
| `https://www.tokopedia.com/bhob/elengia-reed-diffuser-150ml-by-oditi-bali-aromaterapi-pengharum-1734506426394118008/review` | 404 |
| `https://www.tokopedia.com/bhob/plumeria-reed-diffuser-150ml-by-oditi-bali-aromaterapi-pengharum-1734506060886411128/review` | 404 |
| `https://www.tokopedia.com/bhob/cupressus-reed-diffuser-150ml-by-oditi-bali-aromaterapi-pengharum-1734506008595826552/review` | 404 |
| `https://www.tokopedia.com/bhob/eid-special-hampers-cappadocia-series-by-b-h-o-b-teh-herbal-dan-sabun-natural-1734441127367182200/review` | 404 |
| `https://www.tokopedia.com/bhob/eid-special-hampers-doha-series-by-b-h-o-b-teh-herbal-dan-sabun-natural-1734440657067018104/review` | 404 |
| `https://www.tokopedia.com/bhob/eid-special-hampers-morocco-series-by-b-h-o-b-teh-herbal-dan-sabun-natural-1734440607424481144/review` | 404 |
| `https://www.tokopedia.com/bhob/eid-special-hampers-marrakech-series-by-b-h-o-b-sabun-natural-1734440453223647096/review` | 404 |
| `https://www.tokopedia.com/bhob/serenity-chai-teh-herbal-herbal-tea-in-bags-kantong-teh/review` | 404 |
| `https://www.tokopedia.com/bhob/bamboo-charcoal-seaweed-scrub-bar-soap-sabun-natural-120gr/review` | 404 |
| `https://www.tokopedia.com/bhob/oat-seaweed-scrub-bar-soap-sabun-natural-120gr/review` | 404 |
| `https://www.tokopedia.com/bhob/power-chai-herbal-infusion-in-bags-kantong-teh/review` | 404 |
| `https://www.tokopedia.com/bhob/coffee-seaweed-scrub-bar-soap-sabun-natural-120gr/review` | 404 |

Competitor product-level review pages sampled for the expansion did not encounter login, CAPTCHA, or 404 blocks. The Body Shop shop-level `/review` page exposed summary metadata but not individual reviews in the public fetched view, so individual review coding used product-level pages instead.

## BHOB Review Availability Diagnosis

BHOB remains below 20 review rows after public collection. The likely causes are low public Tokopedia review volume and product pages without accessible review routes, not a collection cap.

Observed public evidence:

| BHOB Public Signal | Observation |
|---|---|
| Shop-level Tokopedia metadata | 5.0 rating, 29 ratings, 6 shop reviews, 211 sold |
| Product-level review pages with visible review text | 4 pages, 1 review each |
| Product-level review pages returning 404 | 14 tested URLs |
| Review scarcity interpretation | BHOB has a digital proof-density gap relative to competitors, even where satisfaction appears positive |

This scarcity should not be normalized or hidden. It is a strategic finding: BHOB needs more visible customer proof and review-generation pathways before making strong marketplace trust claims.

## Marketplace Collection Limits

Public Tokopedia pages usually exposed only selected first-page reviews, often 10 visible reviews per product page, not full review history. Individual review star ratings were usually not exposed in fetched markdown, so the product summary rating was stored in `rating` with the limitation documented in `observed_fact_notes`.

Rows marked `truncated_snippet` preserve only the visible snippet shown by Tokopedia. No hidden text was inferred.
