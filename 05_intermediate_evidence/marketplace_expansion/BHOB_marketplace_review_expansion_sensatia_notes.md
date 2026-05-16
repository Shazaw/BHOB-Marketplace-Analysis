# Sensatia Tokopedia Marketplace Review Expansion Notes

Collection date: 2026-05-15

Scope: public Tokopedia product-level review pages visible without login, CAPTCHA, credentials, GraphQL/API bypass, or forced access. Usernames were not stored.

## Product Pages Sampled

- `https://www.tokopedia.com/sensatia/sensatia-original-soapless-facial-cleanser-220ml-7-4-fl-oz-1729383038466295148/review` - 10 rows captured
- `https://www.tokopedia.com/sensatia/sensatia-seastem-marine-essence-150ml-5-1-fl-oz-1729383040212501868/review` - 10 rows captured
- `https://www.tokopedia.com/sensatia/sensatia-hydrating-body-wash-500ml-1729383060358792556/review` - 10 rows captured
- `https://www.tokopedia.com/sensatia/sensatia-pouty-lips-sugar-lip-scrub-20ml-1729799227470809034/review` - 10 rows captured
- `https://www.tokopedia.com/sensatia/sensatia-hydrating-body-lotion-500ml-1729383060395951468/review` - 10 rows captured
- `https://www.tokopedia.com/sensatia/sensatia-sandalwood-dream-facial-toner-120ml-4-fl-oz-1729383059741312364/review` - 10 rows captured

## Counts

- Total rows captured: 60
- Full visible text rows: 53
- Truncated snippet rows: 7

## Inaccessible Pages

- None encountered among the sampled review pages. Static fetches displayed the first public review page for each product.

## Limits Encountered

- Tokopedia pages display a JavaScript notice, but public static markdown still exposed review summaries and visible review text for sampled pages.
- Review pages exposed 10 visible reviews per sampled first page. Pagination links were visible, but this collection stayed within the public static page output and did not use API/GraphQL calls or bypass techniques.
- Some reviews were truncated by Tokopedia with `Selengkapnya`; only the visible snippet was stored and marked `truncated_snippet`.
- Individual review star ratings were not exposed in the fetched markdown; product summary rating was used as instructed.
- Existing template rows were checked for Sensatia URLs/text. The five already sampled URLs were not reused.
