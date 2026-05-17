# BHOB Instagram Social Collection Notes

Date: 2026-05-15

## Scope And Guardrails

Target accounts:

- `https://www.instagram.com/bumiherbsoditibali/`
- `https://www.instagram.com/bumiherbs.official/`
- `https://www.instagram.com/oditibali.official/`
- `https://www.instagram.com/sensatiabotanicals/`
- `https://www.instagram.com/utamaspice/`
- `https://www.instagram.com/thebodyshopindo/`

Collection constraints followed:

- Used unauthenticated, low-rate public fetches only.
- Did not use credentials, private content, paid scraping services, GraphQL/API bypassing, endpoint guessing, anti-bot circumvention, browser automation to evade restrictions, or proxies.
- Did not write `social_post` or `social_comment` rows because no actual public post/comment evidence was visible in the fetched content.

## Access Tests Performed

Method: one public markdown fetch per profile URL through the available web fetch tool. Sensatia was retested with the corrected public URL `https://www.instagram.com/sensatiabotanicals/`.

Observed response pattern for all six URLs:

- Returned a generic Instagram page shell titled `Instagram`.
- Returned embedded/base64 image content and generic page assets.
- Did not expose account-specific HTML or markdown containing post grid links, post URLs, dates, captions, visible engagement metrics, comment text, or commenter handles.
- The content was effectively not usable as public evidence for structured post/comment capture.

No additional requests were made to hidden endpoints, GraphQL, mobile endpoints, API endpoints, or suspected internal data URLs.

## Result Per Account

| Account | Direct public fetch result | Post URLs visible | Dates visible | Captions visible | Metrics visible | Comments visible | Rows captured |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bumiherbsoditibali` | Generic Instagram shell only | No | No | No | No | No | 0 |
| `bumiherbs.official` | Generic Instagram shell only | No | No | No | No | No | 0 |
| `oditibali.official` | Generic Instagram shell only | No | No | No | No | No | 0 |
| `sensatiabotanicals` | Generic Instagram shell only | No | No | No | No | No | 0 |
| `utamaspice` | Generic Instagram shell only | No | No | No | No | No | 0 |
| `thebodyshopindo` | Generic Instagram shell only | No | No | No | No | No | 0 |

## Accessibility Finding

Instagram profile pages are not directly accessible from this environment for ethical structured collection. The unauthenticated public profile fetches do not provide account-specific post or comment evidence in accessible HTML/markdown. Because the required evidence is not visible, automated row creation would risk fabricating data or relying on restricted/non-public mechanisms.

Conclusion: direct collection from this environment is not appropriate for this Instagram task. Use browser-assisted/manual capture from public Instagram pages only.

## Real Rows Captured

Real `social_post` rows captured in canonical dataset: 327

Real `social_comment` rows captured in canonical dataset: 250

Collection note: direct unauthenticated fetch still exposed only Instagram shell content. Rows were collected only after the user opened a normal Chrome browser session and authenticated manually. The collection read browser-rendered public Instagram UI only.

Canonical post rows by account:

- `bumiherbsoditibali`: 22
- `bumiherbs.official`: 30
- `oditibali.official`: 35
- `sensatiabotanicals`: 90
- `utamaspice`: 64
- `thebodyshopindo`: 86

Canonical social comment rows by account:

- `bumiherbsoditibali`: 1
- `sensatiabotanicals`: 80
- `utamaspice`: 36
- `thebodyshopindo`: 133

Cleanup note: browser collection briefly over-collected comments and included some collaborator/related-account URLs and UI artifacts. The canonical datasets were cleaned to target-account URL owners only, removed non-comment UI artifacts such as `More posts from...`, capped `social_comment` rows at 250, and preserved the full pre-cleanup files and excluded overflow in `05_intermediate_evidence/instagram_visible/`.

## TikTok Browser Collection Addendum

TikTok direct fetches exposed loading/wait pages, so TikTok evidence was collected from normal browser-rendered public UI through the same Chrome CDP bridge pattern used for Instagram. No passwords, cookies, browser storage, hidden endpoints, private APIs or anti-bot bypasses were requested or stored.

Real TikTok `social_post` rows captured in canonical dataset: 220

Real TikTok `social_comment` rows captured in canonical dataset: 84

Canonical TikTok post rows by account:

- `bumiherbsoditibali`: 40
- `sensatiabotanicals`: 60
- `utamaspice`: 60
- `thebodyshopindo`: 60

Canonical TikTok social comment rows by account:

- `bumiherbsoditibali`: 5
- `sensatiabotanicals`: 17
- `utamaspice`: 21
- `thebodyshopindo`: 41

Collection note: every collected TikTok post URL was checked for visible public comments. Comment rows were appended only from explicit TikTok `comment-level-1` text visible in the rendered comments panel. Posts with no visible comment body were left at zero rather than inferred from visible comment counts. TikTok collection artifacts are retained in `05_intermediate_evidence/tiktok_visible/`.

## Browser-Assisted Manual Workflow

Use a normal browser session to view only public Instagram pages/posts. Do not use automation intended to bypass rate limits, login walls, private content controls, or anti-bot controls. If Instagram requires login to view content, only proceed if the researcher has ordinary authorized access and the content is public to that account; do not collect from private accounts or restricted audiences.

Playwright MCP is configured in project-local `opencode.json` to attach to a manually opened Chrome session through a CDP bridge. The researcher authenticates manually in the browser if Instagram requires it. Passwords, cookies and exported session data must not be requested, stored, printed or copied into project files.

### Post Collection Target

Collect 300-400 total public Instagram posts from the last 4-6 months, replacing template `collection_target` rows with observed post-level rows.

Suggested distribution:

- BHOB umbrella/category accounts: 90-125 posts total across `bumiherbsoditibali`, `bumiherbs.official`, and `oditibali.official`.
- Benchmark accounts: 70-90 posts each from `sensatiabotanicals`, `utamaspice`, and `thebodyshopindo`, adjusted to reach 300-400 total.

Sampling rules:

- Prefer recent posts visible in the public profile grid.
- Include a mix of static image, carousel, reel/video, education, product, promotion, lifestyle, testimonial, and community/brand posts where publicly visible.
- Record the exact post URL before coding fields.
- Open each post in the browser and capture only what is visible on the public post page.
- If a date is visible only as relative time, record the best inferred date and set `date_quality` accordingly.
- Leave fields blank or mark as not visible when not visible; do not infer metrics or comments.

### Comment Collection Target

Collect 200-250 public comments from the same sampled posts where comments are visible.

Suggested distribution:

- BHOB accounts: 50-60 public comments total if available.
- Benchmark accounts: 50-65 public comments per brand if available, adjusted to stay within 200-250 total.

Comment rules:

- Collect only comments visible in the normal browser UI.
- Exclude private messages, hidden replies, deleted comments, and content behind access restrictions.
- Do not attempt to reveal more comments through nonstandard endpoints or automation.
- If the UI provides a normal `View more comments` button, it is acceptable to click slowly and manually, but stop if Instagram blocks or throttles viewing.
- Avoid collecting unnecessary personal data. For this project, comment text and public post context are enough unless the template explicitly requires account identity.

### Evidence Tracking

For each captured post/comment, keep a local research note with:

- Collection date.
- Browser-used public URL.
- Screenshot filename or archive note if screenshots are allowed by project policy.
- Any field that was manually inferred, such as date from relative timestamp.
- Any field that was not visible and intentionally left blank.

## Field Mapping To `BHOB_raw_social_posts_template.csv`

Template columns:

`record_type,brand,platform,account,post_url,post_date,date_quality,post_type,caption,hashtags,likes,comments,views,saves,shares,content_pillars,content_category,visual_style,key_message,strategic_purpose,cta_type,trust_signal_used,audience_reaction_notes,observed_fact_notes,interpretation_notes,why_engagement_likely_happened`

Required mapping:

- `record_type`: use `social_post` for real observed posts.
- `brand`: `BHOB`, `Sensatia Botanicals`, `Utama Spice`, or `The Body Shop Indonesia`.
- `platform`: `Instagram`.
- `account`: Instagram handle without `@`.
- `post_url`: exact public post URL copied from the browser.
- `post_date`: visible or inferred post date.
- `date_quality`: use values such as `exact_visible`, `inferred_from_relative`, `month_visible`, or `not_visible`.
- `post_type`: visible format such as `image`, `carousel`, `reel`, `video`, or `manual_unknown`.
- `caption`: exact visible caption text; preserve wording, but avoid adding hidden/expanded text unless manually expanded in the normal UI.
- `hashtags`: hashtags visible in caption, comma-separated or space-separated consistently.
- `likes`: visible like count only; blank if hidden/not visible.
- `comments`: visible comment count only; blank if hidden/not visible.
- `views`: visible reel/video view count only; blank if hidden/not visible.
- `saves`: leave blank unless visibly shown in ordinary UI.
- `shares`: leave blank unless visibly shown in ordinary UI.
- `content_pillars`: coder-assigned category based on observed content.
- `content_category`: coder-assigned more specific category.
- `visual_style`: coder-assigned visual description based on visible media.
- `key_message`: coder summary of the post's primary message.
- `strategic_purpose`: coder-assigned purpose, such as awareness, education, conversion, trust-building, community, promotion.
- `cta_type`: visible call-to-action type, such as shop, comment, DM, link-in-bio, save/share, none.
- `trust_signal_used`: visible trust signal, such as certification, ingredient transparency, testimonial, founder/expert, social proof, sustainability, none.
- `audience_reaction_notes`: brief observed reaction summary from visible public comments/metrics.
- `observed_fact_notes`: factual notes only, including what was visible/not visible.
- `interpretation_notes`: coder interpretation separated from observed facts.
- `why_engagement_likely_happened`: analytic hypothesis after evidence is collected.

## Field Mapping To `BHOB_raw_comments_reviews_template.csv`

Template columns:

`record_type,brand,platform,account,source_url,product_url,review_url,source_post_url,product_or_post,date,date_quality,rating,text,text_completeness,themes,primary_theme,secondary_theme,sentiment,purchase_stage,trust_signal,purchase_signal,emotional_signal,complaint_type,observed_fact_notes,interpretation_notes`

Required mapping for Instagram comments:

- `record_type`: use `social_comment` for real observed Instagram comments.
- `brand`: brand associated with the Instagram account/post.
- `platform`: `Instagram`.
- `account`: Instagram handle without `@`.
- `source_url`: exact public post URL where the comment was observed.
- `product_url`: leave blank unless the comment points to a visible product URL.
- `review_url`: leave blank for Instagram comments unless a public comment-specific URL is available.
- `source_post_url`: exact public post URL.
- `product_or_post`: short post identifier, product name, or post topic.
- `date`: visible comment date if shown; otherwise blank or inferred only if defensible.
- `date_quality`: `exact_visible`, `relative_visible`, `not_visible`, or similar.
- `rating`: blank for Instagram comments unless a rating is explicitly present, which is unlikely.
- `text`: exact visible comment text.
- `text_completeness`: `full_visible`, `truncated_visible`, or `not_collected`.
- `themes`: coder-assigned themes based on comment text.
- `primary_theme`: main theme.
- `secondary_theme`: optional secondary theme.
- `sentiment`: coder-assigned sentiment such as positive, neutral, negative, mixed, question, spam/irrelevant.
- `purchase_stage`: coder-assigned stage, such as awareness, consideration, purchase_intent, post_purchase, loyalty, not_applicable.
- `trust_signal`: trust cue mentioned by the commenter, if any.
- `purchase_signal`: purchase intent or ownership signal, if any.
- `emotional_signal`: expressed emotion, if any.
- `complaint_type`: complaint category if negative; blank otherwise.
- `observed_fact_notes`: factual visibility notes, including if commenter identity/date was not recorded.
- `interpretation_notes`: coder interpretation separated from observed facts.

## Ethical Decision Rule

Only create real rows when the public browser view shows the actual post/comment evidence. If a field is unavailable, leave it blank or mark it as not visible. Do not use hidden network calls, private account access, scraped datasets, third-party bypass services, or anti-bot circumvention to fill missing Instagram fields.
