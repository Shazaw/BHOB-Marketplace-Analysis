# The Body Shop Indonesia Tokopedia Review Expansion Notes

Collection date: 2026-05-15

Scope: public Tokopedia product-level review pages visible without login, CAPTCHA, credentials, private content, API, or GraphQL bypass.

## Product Pages Sampled

- https://www.tokopedia.com/tbs-official/etalase/sold?sort=7
- https://www.tokopedia.com/tbs-official/etalase/sold/page/2?sort=7
- https://www.tokopedia.com/tbs-official/review
- https://www.tokopedia.com/tbs-official/the-body-shop-black-musk-body-mist-fragrance-100ml-perfume-1729423285828356650/review
- https://www.tokopedia.com/tbs-official/the-body-shop-vanilla-body-mist-100ml-perfume-1729423285883669034/review
- https://www.tokopedia.com/tbs-official/the-body-shop-guarana-and-coffee-energising-cleanser-face-wash-150ml-1729423802517588522/review
- https://www.tokopedia.com/tbs-official/the-body-shop-moringa-fragrance-body-mist-100ml-1729423286208137770/review
- https://www.tokopedia.com/tbs-official/the-body-shop-tea-tree-oil-10ml/review
- https://www.tokopedia.com/tbs-official/the-body-shop-white-musk-deodorant-roll-on-50ml-1729573181411133994/review
- https://www.tokopedia.com/tbs-official/the-body-shop-tea-tree-face-wash-60ml/review
- https://www.tokopedia.com/tbs-official/the-body-shop-mango-body-mist-100ml-1729423286221769258/review

## Review Rows Captured Per Product

- The Body Shop Black Musk Body Mist Fragrance 100ml Perfume - 126290147, Standar: 10 rows
- The Body Shop Vanilla Body Mist 100ml Perfume - 112710034, Standar: 10 rows
- The Body Shop Guarana And Coffee Energising Cleanser Face Wash 150ml - 145590007, Standar: 10 rows
- The Body Shop Tea Tree Oil 10ml: 10 rows
- The Body Shop White Musk Deodorant Roll-On 50ml - 126001103, Standar: 10 rows
- The Body Shop Tea Tree Face Wash 60ml: 10 rows
- The Body Shop Mango Body Mist 100ml - 112500774, Standar: 10 rows
- The Body Shop Moringa Fragrance Body Mist 100ml - 112620639, Standar: 0 rows captured; sampled but not needed after 70-row target was reached and one visible selected-review text appeared duplicated on the page.

Total captured: 70 marketplace_review rows.

## Full vs Truncated Counts

- full_visible_text: 56 rows
- truncated_snippet: 14 rows

## Inaccessible Pages

- No sampled product-level review pages were blocked by login, CAPTCHA, or inaccessible-page errors during collection.
- The shop-level review page https://www.tokopedia.com/tbs-official/review exposed summary metadata and pagination text but no individual review rows in the fetched public view, so it was not used for individual review capture.

## Limits Encountered

- Tokopedia pages state JavaScript is required, but the fetched public review pages still exposed selected visible review text for sampled products.
- Individual review star ratings were not visible in the fetched review text blocks, so the product summary rating was used in the rating field as requested.
- Usernames were not stored. Visible review text was preserved exactly as captured in the public page text; snippets showing "Selengkapnya" were stored only as visible snippets and marked truncated_snippet.
- Existing user-listed sampled review URLs were avoided: Tea Tree Skin Clearing Facial Wash 250ml, Aloe Roll On Deodorant 50ml, and Ginger Anti Dandruff Shampoo 400ml.
