# Utama Spice Tokopedia Review Expansion Notes

Collection date: 2026-05-15

## Product Pages Sampled

- https://www.tokopedia.com/utamaspice/etalase/sold?sort=7
- https://www.tokopedia.com/utamaspice/etalase/sold/page/2?sort=7
- https://www.tokopedia.com/utamaspice/mint-essential-oil-utama-spice-10ml-100-pure/review
- https://www.tokopedia.com/utamaspice/argan-oil-30ml-utama-spice/review
- https://www.tokopedia.com/utamaspice/begone-bug-1-liter/review
- https://www.tokopedia.com/utamaspice/utama-spice-lavender-essential-oil-10-ml-1729384167395329784/review
- https://www.tokopedia.com/utamaspice/utama-spice-face-serum-30ml-1729384375636297464/review
- https://www.tokopedia.com/utamaspice/peppermint-lip-balm-100-natural-utama-spice-5-gr/review
- https://www.tokopedia.com/utamaspice/utama-spice-castor-oil-60-ml/review
- https://www.tokopedia.com/utamaspice/utama-spice-pillow-spray-100-ml-1729384374765586168/review
- https://www.tokopedia.com/utamaspice/utama-spice-zinc-sunscreen-spf50-75ml-1729448976541256440/review
- https://www.tokopedia.com/utamaspice/utama-spice-pure-energy-essential-oil-blend-roller-10-ml-1729384165687068408/review

## Review Rows Captured Per Product

- Utama Spice Mint Essential Oil 10ml: 10 rows
- Utama Spice Argan Oil 30ml: 10 rows
- Utama Spice Begone Bug 230ml Aluminium: 10 rows
- Utama Spice Lavender Essential Oil 10 ml - 10ml: 10 rows
- Utama Spice Face Serum 30ml - 30 ml: 10 rows
- Utama Spice Peppermint Lip Balm 5 gr: 9 rows
- Utama Spice Castor Oil 60 ml: 10 rows
- Utama Spice Pillow Spray 100 ml - 100ml: 1 row
- Utama Spice ZINC SUNSCREEN SPF50 75ML - 75ml: 0 rows captured in CSV; sampled but not needed after reaching target range.
- Utama Spice Pure Energy Essential Oil Blend Roller 10 ml - 10 ml: 0 rows captured in CSV; sampled but not needed after reaching target range.

Total rows captured: 70 marketplace_review rows.

## Full vs Truncated Counts

- full_visible_text: 62
- truncated_snippet: 8

Rows marked `truncated_snippet` are exact visible snippets where Tokopedia displayed `Selengkapnya`. No hidden text was expanded or inferred.

## Inaccessible Pages

- No sampled public review page was inaccessible during collection.
- Tokopedia pages displayed a JavaScript-required notice, but the public markdown still exposed product summaries and selected review text without login, CAPTCHA, credentials, API/GraphQL bypass, or forced access.

## Limits Encountered

- The public markdown exposed only selected visible reviews per product page, typically `Menampilkan 10` reviews, not all reviews.
- Individual review star ratings were not exposed in the fetched markdown, so the product summary rating was used for the `rating` field as requested.
- Usernames were visible in source pages but were not stored.
- Review text was copied exactly as visible, including spelling, punctuation, emojis, mixed language, and `Selengkapnya` truncation markers.
- Existing sampled Utama Spice URLs in `BHOB_raw_comments_reviews_template.csv` were avoided: Hydrobotanic Face Cream 30 ml, Begone Bug 100 ml, and Virgin Coconut Oil 100 ml.
