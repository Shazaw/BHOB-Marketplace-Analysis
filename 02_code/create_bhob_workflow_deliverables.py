import json
from pathlib import Path

import pandas as pd


BASE = Path.cwd()
NOTEBOOK_PATH = BASE / "BHOB_Digital_Market_Observation_Workflow.ipynb"
WORKBOOK_PATH = BASE / "BHOB_Digital_Market_Observation_Spreadsheet.xlsx"
SOCIAL_TEMPLATE_PATH = BASE / "BHOB_raw_social_posts_template.csv"
COMMENTS_TEMPLATE_PATH = BASE / "BHOB_raw_comments_reviews_template.csv"
OBSERVATION_DATE = "2026-05-15"

SOCIAL_POST_COLUMNS = [
    "record_type", "brand", "platform", "account", "post_url", "post_date", "post_type", "caption",
    "likes", "comments", "views", "saves", "shares", "content_pillars", "visual_style", "cta_type",
    "observed_fact_notes", "interpretation_notes"
]

COMMENTS_REVIEW_COLUMNS = [
    "record_type", "brand", "platform", "source_url", "product_or_post", "date", "rating", "text",
    "themes", "sentiment", "purchase_stage", "observed_fact_notes", "interpretation_notes"
]


def md(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source.strip("\n").splitlines(True)}


def code(source):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.strip("\n").splitlines(True),
    }


def confirmed_source_registry():
    return pd.DataFrame([
        ["BHOB", "Client", "Website", "https://bumiherbsoditibali.com/", "bumiherbsoditibali.com", "robots_checked_website_scrape", "High", "Official e-commerce website", "Confirmed"],
        ["BHOB", "Client", "Instagram Main", "https://www.instagram.com/bumiherbsoditibali/", "bumiherbsoditibali", "browser_assisted_public_observation", "High", "Main BHOB Instagram account", "Confirmed"],
        ["BHOB", "Client", "Instagram Bumi Herbs", "https://www.instagram.com/bumiherbs.official/", "bumiherbs.official", "browser_assisted_public_observation", "High", "Bumi Herbs category account", "Confirmed"],
        ["BHOB", "Client", "Instagram Oditi Bali", "https://www.instagram.com/oditibali.official/", "oditibali.official", "browser_assisted_public_observation", "High", "Oditi Bali category account", "Confirmed"],
        ["BHOB", "Client", "TikTok", "https://www.tiktok.com/@bumiherbsoditibali", "@bumiherbsoditibali", "browser_assisted_public_observation", "Medium", "Public profile observation only", "Confirmed"],
        ["BHOB", "Client", "Shopee", "https://shopee.co.id/bumiherbs.oditibali", "bumiherbs.oditibali", "semi_manual_observation", "Medium", "Treat as semi-manual because product/review access may be login-gated or CAPTCHA-protected", "Confirmed"],
        ["BHOB", "Client", "Tokopedia", "https://www.tokopedia.com/bhob", "bhob", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
        ["Sensatia Botanicals", "Competitor", "Website", "https://www.sensatia.com/", "sensatia.com", "robots_checked_website_scrape", "High", "Premium Bali-rooted wellness benchmark", "Confirmed"],
        ["Sensatia Botanicals", "Competitor", "Instagram", "https://www.instagram.com/sensatiabotanicals/", "sensatiabotanicals", "browser_assisted_public_observation", "High", "Public profile observation only", "Confirmed"],
        ["Sensatia Botanicals", "Competitor", "TikTok", "https://www.tiktok.com/@sensatiabotanicals", "@sensatiabotanicals", "browser_assisted_public_observation", "Medium", "Public profile observation only", "Confirmed"],
        ["Sensatia Botanicals", "Competitor", "Shopee", "https://shopee.co.id/sensatiabotanicals", "sensatiabotanicals", "semi_manual_observation", "Medium", "Treat as semi-manual because product/review access may be login-gated or CAPTCHA-protected", "Confirmed"],
        ["Sensatia Botanicals", "Competitor", "Tokopedia", "https://www.tokopedia.com/sensatia", "sensatia", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
        ["Utama Spice", "Competitor", "Website", "https://utamaspicebali.com/", "utamaspicebali.com", "robots_checked_website_scrape", "High", "Herbal/sustainability authenticity benchmark", "Confirmed"],
        ["Utama Spice", "Competitor", "Instagram", "https://www.instagram.com/utamaspice/", "utamaspice", "browser_assisted_public_observation", "High", "Public profile observation only; website embeds public Instagram feed snippets", "Confirmed"],
        ["Utama Spice", "Competitor", "TikTok", "https://www.tiktok.com/@utamaspice", "@utamaspice", "browser_assisted_public_observation", "Medium", "Public profile observation only", "Confirmed"],
        ["Utama Spice", "Competitor", "Shopee", "https://shopee.co.id/utamaspice", "utamaspice", "low_priority_semi_manual_observation", "Low", "User note: appears inactive or empty", "Confirmed"],
        ["Utama Spice", "Competitor", "Tokopedia", "https://www.tokopedia.com/utamaspice", "utamaspice", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
        ["The Body Shop Indonesia", "Competitor", "Website", "https://www.thebodyshop.co.id/", "thebodyshop.co.id", "robots_checked_website_scrape", "Medium", "High-frequency Indonesian engagement benchmark", "Confirmed"],
        ["The Body Shop Indonesia", "Competitor", "Instagram", "https://www.instagram.com/thebodyshopindo/", "thebodyshopindo", "browser_assisted_public_observation", "High", "Public profile observation only", "Confirmed"],
        ["The Body Shop Indonesia", "Competitor", "TikTok", "https://www.tiktok.com/@thebodyshopindo", "@thebodyshopindo", "browser_assisted_public_observation", "High", "Public profile observation only", "Confirmed"],
        ["The Body Shop Indonesia", "Competitor", "Shopee", "https://shopee.co.id/thebodyshopofficial", "thebodyshopofficial", "semi_manual_observation", "Medium", "Treat as semi-manual because product/review access may be login-gated or CAPTCHA-protected", "Confirmed"],
        ["The Body Shop Indonesia", "Competitor", "Tokopedia", "https://www.tokopedia.com/tbs-official", "tbs-official", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
    ], columns=["brand", "role", "platform", "source_url", "handle_or_query", "collection_method", "priority", "notes", "status"])


def social_collection_targets():
    return pd.DataFrame([
        ["collection_target", "BHOB", "Instagram", "bumiherbsoditibali", "https://www.instagram.com/bumiherbsoditibali/", "", "manual_target", "Collect 40-55 public posts from the last 4-6 months for the umbrella account as part of BHOB's 90-125 post sample.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
        ["collection_target", "BHOB", "Instagram", "bumiherbs.official", "https://www.instagram.com/bumiherbs.official/", "", "manual_target", "Collect 25-35 public posts from the last 4-6 months for the Bumi Herbs category account.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
        ["collection_target", "BHOB", "Instagram", "oditibali.official", "https://www.instagram.com/oditibali.official/", "", "manual_target", "Collect 25-35 public posts from the last 4-6 months for the Oditi Bali category account.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
        ["collection_target", "Sensatia Botanicals", "Instagram", "sensatiabotanicals", "https://www.instagram.com/sensatiabotanicals/", "", "manual_target", "Collect 70-90 public posts from the last 4-6 months for post-level benchmark coding.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
        ["collection_target", "Utama Spice", "Instagram", "utamaspice", "https://www.instagram.com/utamaspice/", "", "manual_target", "Collect 70-90 public posts from the last 4-6 months for post-level benchmark coding.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
        ["collection_target", "The Body Shop Indonesia", "Instagram", "thebodyshopindo", "https://www.instagram.com/thebodyshopindo/", "", "manual_target", "Collect 70-90 public posts from the last 4-6 months for post-level benchmark coding.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
    ], columns=SOCIAL_POST_COLUMNS)


def comments_reviews_seed_rows():
    tokopedia_metadata = [
        ["marketplace_metadata", "BHOB", "Tokopedia", "https://www.tokopedia.com/bhob/product", "Shop product-list metadata", OBSERVATION_DATE, 5.0, "Shop-level public metadata only: rating 5.0 (29) and 211 sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
        ["marketplace_metadata", "BHOB", "Tokopedia", "https://www.tokopedia.com/bhob/review", "Shop review-summary metadata", OBSERVATION_DATE, 5.0, "Review summary metadata only: 29 ratings, 6 reviews, and 100% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
        ["marketplace_metadata", "Sensatia Botanicals", "Tokopedia", "https://www.tokopedia.com/sensatia/product", "Shop product-list metadata", OBSERVATION_DATE, 5.0, "Shop-level public metadata only: rating 5.0 (105.5k shown) and 360k sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
        ["marketplace_metadata", "Sensatia Botanicals", "Tokopedia", "https://www.tokopedia.com/sensatia/review", "Shop review-summary metadata", OBSERVATION_DATE, 5.0, "Review summary metadata only: 105592 ratings, 20812 reviews, and 99% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
        ["marketplace_metadata", "Utama Spice", "Tokopedia", "https://www.tokopedia.com/utamaspice/product", "Shop product-list metadata", OBSERVATION_DATE, 4.9, "Shop-level public metadata only: rating 4.9 (10.3k shown) and 43k sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
        ["marketplace_metadata", "Utama Spice", "Tokopedia", "https://www.tokopedia.com/utamaspice/review", "Shop review-summary metadata", OBSERVATION_DATE, 4.9, "Review summary metadata only: 10320 ratings, 2442 reviews, and 98% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
        ["marketplace_metadata", "The Body Shop Indonesia", "Tokopedia", "https://www.tokopedia.com/tbs-official/product", "Shop product-list metadata", OBSERVATION_DATE, 4.9, "Shop-level public metadata only: rating 4.9 (279.2k shown) and 881k sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
        ["marketplace_metadata", "The Body Shop Indonesia", "Tokopedia", "https://www.tokopedia.com/tbs-official/review", "Shop review-summary metadata", OBSERVATION_DATE, 4.9, "Review summary metadata only: 279211 ratings, 49655 reviews, and 98% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
    ]
    collection_targets = [
        ["collection_target", "BHOB", "Instagram", "https://www.instagram.com/bumiherbsoditibali/; https://www.instagram.com/bumiherbs.official/; https://www.instagram.com/oditibali.official/", "Visible comments on selected BHOB posts", "", "", "Collect 50-60 visible public comments from selected BHOB posts across the three BHOB Instagram accounts; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
        ["collection_target", "Sensatia Botanicals", "Instagram", "https://www.instagram.com/sensatiabotanicals/", "Visible comments on selected Sensatia posts", "", "", "Collect 50-65 visible public comments from selected high-engagement or notable posts in the last 4-6 months; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
        ["collection_target", "Utama Spice", "Instagram", "https://www.instagram.com/utamaspice/", "Visible comments on selected Utama Spice posts", "", "", "Collect 50-65 visible public comments from selected high-engagement or notable posts in the last 4-6 months; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
        ["collection_target", "The Body Shop Indonesia", "Instagram", "https://www.instagram.com/thebodyshopindo/", "Visible comments on selected The Body Shop Indonesia posts", "", "", "Collect 50-65 visible public comments from selected high-engagement or notable posts in the last 4-6 months; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
        ["collection_target", "BHOB", "Marketplace", "https://www.tokopedia.com/bhob/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
        ["collection_target", "Sensatia Botanicals", "Marketplace", "https://www.tokopedia.com/sensatia/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
        ["collection_target", "Utama Spice", "Marketplace", "https://www.tokopedia.com/utamaspice/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
        ["collection_target", "The Body Shop Indonesia", "Marketplace", "https://www.tokopedia.com/tbs-official/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
    ]
    return pd.DataFrame(tokopedia_metadata + collection_targets, columns=COMMENTS_REVIEW_COLUMNS)


def starter_frames():
    source_registry = confirmed_source_registry()

    client_context_facts = pd.DataFrame([
        ["Offline traction", "70+ retail outlets", "Client-provided brief/interview", "Observed fact from client context"],
        ["Channel mix", "85%+ sales from offline retail", "Client-provided brief/interview", "Observed fact from client context"],
        ["Customer base", "Predominantly expatriate, with low tolerance for noisy promotional communication", "Client-provided brief/interview", "Observed fact from client context"],
        ["Digital issue", "Fragmented Instagram ecosystem across four accounts", "Client-provided brief/interview", "Observed fact from client context"],
        ["Content issue", "Posting is inconsistent despite organic reach potential", "Client-provided brief/interview", "Observed fact from client context"],
        ["Paid media", "Zero paid ads historically", "Client-provided brief/interview", "Observed fact from client context"],
        ["Manufacturing credibility", "BPOM CPOTB and CPKB certification", "Client-provided brief/interview", "Trust asset"],
        ["Certification", "Halal certification and 15 certified SKUs", "Client-provided brief/interview", "Trust asset"],
        ["Supply chain", "Direct farmer partnerships across Bali regencies", "Client-provided brief/interview", "Trust asset"],
        ["Institutional credibility", "Osaka World Expo 2025, Bayer Foundation WEA Top 30, BCA Bangga Lokal, G20 2022, Trade Expo Indonesia", "Client-provided brief/interview", "Trust asset"],
        ["Strategic constraint", "Avoid Jakarta-style, noisy promotional repositioning that could alienate expatriate and premium offline base", "Client-provided brief/interview", "Strategic interpretation"],
    ], columns=["fact_area", "fact", "source", "fact_or_interpretation"])

    competitor_benchmark = pd.DataFrame([
        ["Sensatia Botanicals", "Premium Bali-rooted wellness", "Learn how a Bali-origin brand makes premium natural care digitally legible", "Visual consistency, product education, ingredient credibility, retail/export trust", "Ingredient storytelling and premium product education", "Over-polished luxury language could make BHOB feel less grounded", "Needs platform evidence"],
        ["Utama Spice", "Herbal and sustainability-led authenticity", "Learn how herbal origin, sustainability and practical use cases are communicated", "Botanical education, natural remedy framing, Bali authenticity", "Farmer/ingredient/process education", "Unsupported herbal claims or overclaiming benefits", "Needs platform evidence"],
        ["The Body Shop Indonesia", "High-frequency Indonesian digital engagement", "Learn what drives local Indonesian interaction, comments, promos and marketplace review volume", "Cadence, offers, local language, campaign rhythm, social proof", "Selective Q&A formats and comment prompts", "High-noise promo cadence may clash with BHOB positioning", "Needs platform evidence"],
    ], columns=["brand", "benchmark_role", "strategic_learning_goal", "patterns_to_observe", "likely_transferable_to_bhob", "risk_for_bhob", "evidence_status"])

    content_taxonomy = pd.DataFrame([
        ["Ingredient education", "Explains herb, active ingredient, benefit mechanism and safe use", "What is this ingredient and why should I trust it?", "Carousel explainer, reel voiceover, FAQ card", "saves, shares, comments asking use/safety", "Very high", "Avoid medical overclaims"],
        ["Farmer and origin traceability", "Shows direct sourcing, Bali regencies, simplisia, drying and quality process", "Is this authentic or just Bali aesthetic?", "Farmer mini-documentary, sourcing map, process reel", "comments on authenticity, shares, profile visits", "Very high", "Avoid poverty/aesthetic extraction"],
        ["Certification and safety proof", "BPOM CPOTB/CPKB, halal, certified SKUs, quality process", "Is it safe, legal and credible?", "Proof card, behind-the-scenes production, FAQ", "comments about BPOM/halal/sensitive skin", "Very high", "Avoid making posts feel bureaucratic"],
        ["Product ritual and how-to", "Shows how to use tea, soap, balm, shampoo, mask or wash in daily routine", "How do I use it and when?", "Routine reel, shelf-to-use demo, sensitive-skin routine", "views, saves, purchase-intent comments", "High", "Avoid generic influencer routine"],
        ["Wellness lifestyle framing", "Positions product inside calm, mindful, Bali-rooted living", "Does this fit my identity/lifestyle?", "Morning ritual, travel wellness, family-sensitive care", "watch time, shares, emotional comments", "High", "Avoid vague wellness aesthetic without proof"],
        ["Retail availability and discovery", "Shows where to buy offline/online and how to reorder", "Where can I buy it?", "Store locator post, marketplace link explainer, retail shelf proof", "comments asking location, link clicks", "Very high", "Avoid hard-sell captions"],
        ["Institutional credibility", "Turns awards, expos and recognition into digestible trust proof", "Who else trusts this brand?", "World Expo story, BCA/Bayer/G20 credibility timeline", "saves, comments, profile visits", "Very high", "Avoid bragging without customer relevance"],
        ["Testimonials and UGC", "Uses reviews, repeat purchase language and customer routines", "Do real people like me use it?", "Review card, customer quote, repost with consent", "comments, saves, DM inquiries", "High", "Avoid collecting personal data unnecessarily"],
        ["Founder/community narrative", "Humanizes women-led team, farmer partners and mission", "Who is behind this and what do they stand for?", "Founder note, small-team production story, community event", "comments, shares, trust language", "Medium-high", "Avoid overexposing founders if capacity is low"],
        ["Promotion", "Discounts, bundles, campaign mechanics, live shopping", "Is there a deal now?", "Bundle card, limited offer, marketplace campaign", "conversion, comments, voucher clicks", "Selective only", "High risk if too frequent/noisy"],
    ], columns=["content_pillar", "definition", "customer_question", "example_formats", "metrics_to_track", "bhob_fit", "risk_notes"])

    trust_signal_framework = pd.DataFrame([
        ["BPOM CPOTB and CPKB", "Turns herbal/natural claims into regulated manufacturing credibility", "Certificate mention, production process, SKU proof", "Dual BPOM-certified small Bali manufacturer", "Simple proof cards and production BTS", "Too technical if not translated to consumer benefit"],
        ["Halal certification", "Reduces purchase anxiety for Indonesian local consumers", "Halal logo, FAQ, product page proof", "Halal certification", "Halal-safe care/tea captions", "Token logo use without context"],
        ["15 certified SKUs", "Signals product seriousness beyond handmade hobby brand", "SKU list, product page certification references", "15 certified SKUs", "Certified product lineup carousel", "Overcrowded catalogue posts"],
        ["70+ retail outlets", "Offline presence becomes digital social proof", "Store list, shelf images, retailer logos if permitted", "Premium supermarkets and organic stores", "Where-to-buy map and retail proof", "Retail logo usage without permission"],
        ["Direct farmer partnerships", "Supports authenticity, traceability and sustainability", "Sourcing stories, partner regions, ingredient journey", "Bali farmer network", "Farm-to-formulation stories", "Romanticized claims without specifics"],
        ["Institutional recognition", "Third-party proof without paid ads", "Expo/award references and dates", "World Expo, Bayer, BCA, G20, Trade Expo", "Credibility timeline", "Bragging tone if not tied to customer benefit"],
        ["Repeat purchase language", "Shows post-purchase satisfaction and habit formation", "Marketplace reviews, customer quotes", "Strong offline repeat purchases", "Review cards and reorder reminders", "Using quotes without consent if identifiable"],
        ["Low-noise communication", "Preserves existing expatriate and premium trust", "Cadence quality, non-aggressive CTAs", "Existing customer sensitivity", "Quiet authority editorial calendar", "Underposting or unclear purchase path"],
    ], columns=["trust_signal", "why_it_matters", "evidence_to_collect", "bhob_asset", "best_content_translation", "risk_if_overused"])

    bhob_gap_assessment = pd.DataFrame([
        ["Account fragmentation", "Four Instagram accounts split awareness across umbrella and product brands", "Audience lacks one clear point of reference", "Make @bumiherbsoditibali the discovery/trust hub; define product accounts by category role", "High", "Follower overlap, post frequency, engagement by account"],
        ["Inconsistent cadence", "Posting happens in active and quiet periods", "Algorithmic reach and customer memory weaken", "Adopt a low-noise but reliable cadence, e.g. 3 high-quality posts/week across ecosystem", "High", "Last 90 days post dates and engagement"],
        ["Offline proof not translated digitally", "70+ outlets and institutional credibility are not always obvious online", "New local consumers cannot see why BHOB is trustworthy", "Turn retail, certification and awards into recurring proof points", "High", "Profile audit and content coding"],
        ["Customer journey clarity", "Discovery, trust and purchase path across IG, website and marketplace may be unclear", "Interested users may ask where to buy or drop off", "Add clear link architecture, store locator, marketplace/product link mapping", "High", "Bio links, website paths, marketplace URLs"],
        ["Local Indonesian relevance", "Existing base is expatriate; local market needs more education and safety proof", "Over-localizing too aggressively may alienate premium base", "Use bilingual calm education instead of loud promo localization", "Medium-high", "Comment language, local FAQ, marketplace review themes"],
        ["Review intelligence", "Offline repeat purchase is strong but not converted into digital proof", "Brand misses authentic social proof and unmet need signals", "Monitor reviews/comments monthly and convert anonymized patterns into content", "Medium", "Marketplace and comment samples"],
    ], columns=["area", "observed_context", "strategic_risk", "recommended_decision", "priority", "evidence_needed"])

    high_performing_formats = pd.DataFrame([
        ["Ingredient explainer carousel", "Education-led natural brands often use simple ingredient-benefit structures", "Explain mugwort, beluntas, seaweed, rosella, turmeric, chai ingredients with safe-use framing", "Answers safety/effectiveness concerns before purchase", "1 per week", "No disease cure claims", "Saves, shares, comments asking usage"],
        ["Farmer-to-formulation reel", "Authenticity brands show origin and process", "Show Bali sourcing, simplisia, solar drying, in-house processing", "Differentiates from white-label/reseller brands", "2 per month", "Avoid exploiting farmer imagery", "Comments about authenticity and origin"],
        ["Quiet proof card", "Trust-building brands simplify certifications and awards", "BPOM CPOTB/CPKB, halal, 15 certified SKUs, World Expo/Bayer/BCA/G20 proof", "Converts institutional credibility into consumer trust", "1 per week", "Tie proof to customer benefit", "Profile visits, saves, DMs"],
        ["Sensitive-skin Q&A reel", "Beauty/wellness comments often ask safety, skin type and use case questions", "Answer 'safe for sensitive skin?', 'how often?', 'for kids/elderly?'", "Directly maps to Oditi and Marsh & Mugs needs", "1 per week", "Avoid medical certainty", "Question comments and saves"],
        ["Where-to-buy/store locator post", "Consumers often need availability clarity", "Map Pepito, Bintang, Sesa, Growell, Sarinah, website and marketplace", "Bridges offline strength to digital conversion", "2 per month", "Keep low-noise, utility-first", "Link clicks and location comments"],
        ["Anonymized review theme card", "UGC/reviews create trust without hard selling", "Use review phrases around scent, texture, repeat buying, effectiveness after removing identifiers", "Uses real customer language", "2 per month", "Do not expose personal identifiers", "Comments, shares, purchase intent"],
    ], columns=["format", "competitor_pattern_to_observe", "bhob_adaptation", "why_it_can_work", "suggested_cadence", "risk_guardrail", "evidence_to_validate"])

    continuous_monitoring = pd.DataFrame([
        ["Instagram post benchmark", "BHOB + 3 competitors", "Weekly", "Last 10-20 posts/account", "post type, caption pillar, likes, comments, views, date", "Which content types create engagement without noisy posting"],
        ["Instagram comment themes", "Selected high/low performing posts", "Weekly", "Top/recent 20-50 comments/post where visible", "purchase intent, safety questions, price sensitivity, social proof", "What consumers need before trusting and buying"],
        ["TikTok short-form benchmark", "Competitor public videos/search", "Weekly", "Top 10 recent relevant videos/brand", "hook, structure, trend use, views, comments, questions", "Which short-form formats can be adapted quietly"],
        ["Marketplace reviews", "Shopee/Tokopedia product pages", "Monthly", "30-50 recent reviews/product or category", "rating, review theme, disappointment triggers, repeat purchase", "Post-purchase needs versus brand promise"],
        ["Website trust audit", "Official websites", "Monthly", "Core pages only", "trust signals, ingredient claims, store locator, product education", "Discoverability and proof-point improvements"],
        ["BHOB customer journey audit", "IG bio, link-in-bio, website, marketplace", "Monthly", "All active purchase paths", "click path clarity, duplicate messaging, broken links", "Reduce drop-off from discovery to purchase"],
    ], columns=["monitoring_area", "source", "frequency", "sample_size", "metrics_or_tags", "decision_supported"])

    recommendation_prioritization = pd.DataFrame([
        ["Define account roles before increasing content volume", "STP and digital strategy", "High", "Medium", "Low", "P1", "Fixes fragmentation while preserving low-noise positioning"],
        ["Use @bumiherbsoditibali as umbrella discovery and trust hub", "Digital strategy", "High", "Medium", "Low", "P1", "Creates a clear customer reference point for BHOB credibility"],
        ["Convert offline proof into recurring digital proof points", "Digital strategy", "High", "Low", "Low", "P1", "Uses existing assets: retail outlets, BPOM, halal, awards, farmers"],
        ["Build bilingual educational content for Indonesian consumers", "STP and content strategy", "High", "Medium", "Medium", "P1", "Educates locals without abandoning expatriate audience"],
        ["Create a monthly review/comment intelligence loop", "Marketplace/customer assessment", "Medium-high", "Low", "Low", "P2", "Turns real customer language into content and product insights"],
        ["Use selective micro-influencer/UGC only where values fit", "Digital strategy", "Medium", "Medium", "Medium", "P2", "Adds social proof while avoiding generic promo noise"],
        ["Avoid flash-sale/high-frequency promo playbook as primary strategy", "Recommendation prioritization", "Medium", "Low", "High", "Do not prioritize", "May improve short-term engagement but risks premium Bali-rooted trust"],
    ], columns=["recommendation", "work_plan_phase", "impact", "effort", "risk_to_low_noise_positioning", "priority", "why"])

    method_notes = pd.DataFrame([
        ["Instagram", "Use manual audit, official account insights for owned accounts, or a permitted third-party export. Do not bypass login walls or collect private data.", "Store post URL, date, public metrics, caption tags, anonymized comment themes only.", "Separates observed metrics from interpretation."],
        ["TikTok", "Use public account/video audit or platform export where permitted. Avoid automated scraping that violates terms.", "Store video URL, hook, structure, visible metrics, anonymized comment themes.", "Focus on consumer questions and intent signals."],
        ["Shopee/Tokopedia", "Use public review sampling manually or allowed seller/export tools. Do not store unnecessary usernames.", "Store product, rating, review text, review date, theme tags, issue triggers.", "Compare post-purchase language against brand claims."],
        ["Official websites", "Check robots.txt before requests, rate-limit, collect only public page text and trust signals.", "Store URL, title, headings, claims, trust signals, scrape timestamp.", "Useful for positioning and SEO/discoverability benchmark."],
        ["Interpretation", "All findings should label source type and evidence strength.", "Keep raw observation and strategic implication in separate columns.", "Prevents overclaiming from small samples."],
    ], columns=["source_type", "ethical_collection_rule", "minimum_necessary_data", "analysis_note"])

    raw_social_posts = social_collection_targets()
    raw_comments_reviews = comments_reviews_seed_rows()
    website_observations = pd.DataFrame(columns=[
        "brand", "url", "scrape_allowed", "title", "meta_description", "h1_h2_headings", "detected_trust_signals", "detected_claim_themes", "observed_fact_notes", "interpretation_notes", "scrape_timestamp"
    ])
    engagement_pattern_analysis = pd.DataFrame(columns=[
        "brand", "platform", "content_pillar", "post_count", "median_likes", "median_comments", "median_views", "engagement_proxy", "interpretation"
    ])
    customer_theme_map = pd.DataFrame([
        ["purchase_intent", "Asks price, where to buy, stock, link or use instructions", "harga, beli, dimana, link, checkout, stock", "Pre-purchase", "Make path to purchase clearer", "Store locator and marketplace link posts"],
        ["safety_skin_sensitivity", "Asks about safety for sensitive skin, children, elderly, pregnancy, allergy", "aman, sensitif, eczema, gatal, alergi, anak, ibu hamil", "Pre/post-purchase", "Safety proof is a key trust driver", "BPOM/halal/sensitive-skin FAQ"],
        ["effectiveness", "Reports whether product works or asks if it works", "works, efektif, ampuh, cocok, hasil", "Pre/post-purchase", "Claims must be supported by real use language", "Review-led benefit posts"],
        ["scent_texture", "Mentions smell, taste, texture, absorption or sensory experience", "wangi, bau, rasa, tekstur, lengket, lembut", "Post-purchase", "Sensory details drive satisfaction/disappointment", "Product ritual demos and review cards"],
        ["authenticity_origin", "Mentions natural, Bali, herbal, original, farmer, local", "natural, herbal, Bali, asli, organik, petani", "Pre/post-purchase", "Origin can differentiate BHOB", "Farmer-to-formulation stories"],
        ["price_value", "Mentions expensive, worth it, discount, bundle, value", "mahal, worth, murah, diskon, promo, value", "Pre/post-purchase", "Premium requires proof, not constant discount", "Explain quality, certifications and dosage/value"],
        ["repeat_purchase", "Mentions repurchase, subscription, loyal usage", "repurchase, beli lagi, langganan, repeat", "Post-purchase", "Repeat buying is strong social proof", "Anonymized repeat-purchase proof"],
        ["shipping_packaging", "Mentions delivery speed, damage, packaging, leaks", "pengiriman, packing, bocor, rusak, cepat", "Post-purchase", "Operational details affect marketplace trust", "Marketplace PDP and packaging FAQ"],
    ], columns=["theme", "definition", "example_keywords", "pre_purchase_or_post_purchase", "strategic_implication", "bhob_content_response"])

    return {
        "README": pd.DataFrame([
            ["Purpose", "Strategic evidence base for BHOB digital market observation, not mass scraping."],
            ["How to use", "Run the notebook in Google Colab, fill source URLs, import manual/official exports, then export/update this workbook."],
            ["Ethics", "Use public or owned data only, rate-limit, respect robots.txt, and avoid unnecessary personal identifiers."],
            ["Status", "Workbook contains confirmed source registry, Tokopedia metadata rows, collection targets, client-context facts and analysis templates. Social post and individual comment/review text still require manual/browser-assisted capture."],
        ], columns=["item", "description"]),
        "source_registry": source_registry,
        "client_context_facts": client_context_facts,
        "competitor_benchmark": competitor_benchmark,
        "content_taxonomy": content_taxonomy,
        "trust_signal_framework": trust_signal_framework,
        "bhob_gap_assessment": bhob_gap_assessment,
        "high_performing_formats": high_performing_formats,
        "continuous_monitoring": continuous_monitoring,
        "recommendation_prioritization": recommendation_prioritization,
        "customer_theme_map": customer_theme_map,
        "raw_social_posts": raw_social_posts,
        "raw_comments_reviews": raw_comments_reviews,
        "website_observations": website_observations,
        "engagement_patterns": engagement_pattern_analysis,
        "method_notes": method_notes,
    }


NOTEBOOK_CELLS = [
    md("""
# BHOB Digital Market Observation Workflow

This Colab-ready notebook creates a structured evidence base for BHOB's digital marketing strategy. It is designed for strategic observation, not mass scraping.

Core question: how can BHOB become more digitally discoverable and trusted among local Indonesian wellness consumers while preserving its authentic, sustainable, Bali-rooted, low-noise positioning?

Deliverables generated by this notebook:

- Competitor digital benchmark table
- Content taxonomy
- Engagement pattern analysis
- Customer comment and marketplace review theme map
- Trust-signal framework
- High-performing content format examples
- BHOB gap assessment
- Continuous monitoring recommendations
- Excel workbook and optional Google Sheets upload
"""),
    md("""
## Ethical Scope

Use only public, owned, manually collected, or officially/permissibly exported data.

Do not bypass login walls, private content, anti-bot controls, or platform restrictions. Do not store unnecessary personal identifiers. For comments and reviews, store public source URL and anonymized theme language unless a username is analytically necessary.

This notebook supports three compliant collection modes:

- Public official website scraping after robots.txt checks and rate limiting.
- Manual or official-export inputs for Instagram, TikTok, Shopee, and Tokopedia.
- Optional Google Sheets export after Colab authorization.
"""),
    code("""
!pip -q install pandas openpyxl requests beautifulsoup4 gspread google-auth
"""),
    code("""
from __future__ import annotations

import re
import time
import json
import math
import datetime as dt
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib import robotparser

import pandas as pd
import requests
from bs4 import BeautifulSoup
"""),
    code("""
PROJECT_NAME = "BHOB Digital Market Observation"
EXPORT_XLSX = Path("/content/BHOB_Digital_Market_Observation_Spreadsheet.xlsx")
INPUT_DIR = Path("/content/bhob_inputs")
INPUT_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "BHOBResearchBot/1.0 (+strategic market observation; public data only)"
REQUEST_DELAY_SECONDS = 3
MAX_PAGES_PER_SITE = 5

BRANDS = [
    {"brand": "BHOB", "role": "Client", "benchmark_role": "Bali-rooted herbal wellness house of brands"},
    {"brand": "Sensatia Botanicals", "role": "Competitor", "benchmark_role": "Premium Bali-rooted wellness"},
    {"brand": "Utama Spice", "role": "Competitor", "benchmark_role": "Herbal and sustainability-led authenticity"},
    {"brand": "The Body Shop Indonesia", "role": "Competitor", "benchmark_role": "High-frequency Indonesian digital engagement"},
]
"""),
    code("""
source_registry = pd.DataFrame([
    ["BHOB", "Client", "Website", "https://bumiherbsoditibali.com/", "bumiherbsoditibali.com", "robots_checked_website_scrape", "High", "Official e-commerce website", "Ready"],
    ["BHOB", "Client", "Instagram", "https://www.instagram.com/bumiherbsoditibali/", "bumiherbsoditibali", "manual_or_permitted_export", "High", "Umbrella/in-house brand account", "Ready"],
    ["BHOB", "Client", "Instagram", "https://www.instagram.com/oditibali.official/", "oditibali.official", "manual_or_permitted_export", "High", "Oditi Bali product/benefit account", "Ready"],
    ["BHOB", "Client", "Instagram", "https://www.instagram.com/bumiherbs.official/", "bumiherbs.official", "manual_or_permitted_export", "High", "Bumi Herbs product/benefit account", "Ready"],
    ["BHOB", "Client", "Instagram", "https://www.instagram.com/marshandmugs/", "marshandmugs", "manual_or_permitted_export", "Medium", "Marsh & Mugs product account", "Ready"],
    ["BHOB", "Client", "TikTok", "", "BHOB / Bumi Herbs / Oditi Bali search", "manual_or_permitted_export", "Medium", "Fill exact account URL if active", "Needs URL"],
    ["BHOB", "Client", "Shopee", "", "BHOB / Bumi Herbs / Oditi Bali search", "manual_review_sampling", "High", "Fill product or shop URLs", "Needs URL"],
    ["BHOB", "Client", "Tokopedia", "", "BHOB / Bumi Herbs / Oditi Bali search", "manual_review_sampling", "High", "Fill product or shop URLs", "Needs URL"],
    ["Sensatia Botanicals", "Competitor", "Website", "https://sensatia.com/", "sensatia.com", "robots_checked_website_scrape", "High", "Premium Bali-rooted wellness benchmark", "Verify"],
    ["Sensatia Botanicals", "Competitor", "Instagram", "https://www.instagram.com/sensatiabotanicals/", "sensatiabotanicals", "manual_or_permitted_export", "High", "Premium Bali-rooted visual/content benchmark", "Verify"],
    ["Sensatia Botanicals", "Competitor", "TikTok", "", "Sensatia Botanicals search", "manual_or_permitted_export", "Medium", "Use public account/search result only", "Needs URL"],
    ["Sensatia Botanicals", "Competitor", "Shopee", "", "Sensatia Botanicals Official", "manual_review_sampling", "High", "Collect public product reviews only", "Needs URL"],
    ["Sensatia Botanicals", "Competitor", "Tokopedia", "", "Sensatia Botanicals Official", "manual_review_sampling", "High", "Collect public product reviews only", "Needs URL"],
    ["Utama Spice", "Competitor", "Website", "https://utamaspicebali.com/", "utamaspicebali.com", "robots_checked_website_scrape", "High", "Herbal/sustainability authenticity benchmark", "Verify"],
    ["Utama Spice", "Competitor", "Instagram", "https://www.instagram.com/utamaspice/", "utamaspice", "manual_or_permitted_export", "High", "Ingredient and sustainability storytelling benchmark", "Verify"],
    ["Utama Spice", "Competitor", "TikTok", "", "Utama Spice search", "manual_or_permitted_export", "Medium", "Use public account/search result only", "Needs URL"],
    ["Utama Spice", "Competitor", "Shopee", "", "Utama Spice Official", "manual_review_sampling", "High", "Collect public product reviews only", "Needs URL"],
    ["Utama Spice", "Competitor", "Tokopedia", "", "Utama Spice Official", "manual_review_sampling", "High", "Collect public product reviews only", "Needs URL"],
    ["The Body Shop Indonesia", "Competitor", "Website", "https://www.thebodyshop.co.id/", "thebodyshop.co.id", "robots_checked_website_scrape", "Medium", "High-frequency Indonesian engagement benchmark", "Verify"],
    ["The Body Shop Indonesia", "Competitor", "Instagram", "https://www.instagram.com/thebodyshopindo/", "thebodyshopindo", "manual_or_permitted_export", "High", "High-frequency Indonesian content and campaign benchmark", "Verify"],
    ["The Body Shop Indonesia", "Competitor", "TikTok", "", "The Body Shop Indonesia search", "manual_or_permitted_export", "High", "Observe short-form trends and questions", "Needs URL"],
    ["The Body Shop Indonesia", "Competitor", "Shopee", "", "The Body Shop Indonesia Official", "manual_review_sampling", "High", "Collect public product reviews only", "Needs URL"],
    ["The Body Shop Indonesia", "Competitor", "Tokopedia", "", "The Body Shop Indonesia Official", "manual_review_sampling", "High", "Collect public product reviews only", "Needs URL"],
], columns=["brand", "role", "platform", "source_url", "handle_or_query", "collection_method", "priority", "notes", "status"])

# Confirmed source registry from the project brief. Social platforms are kept as
# browser-assisted public observation sources to avoid login bypassing.
source_registry = pd.DataFrame([
    ["BHOB", "Client", "Website", "https://bumiherbsoditibali.com/", "bumiherbsoditibali.com", "robots_checked_website_scrape", "High", "Official e-commerce website", "Confirmed"],
    ["BHOB", "Client", "Instagram Main", "https://www.instagram.com/bumiherbsoditibali/", "bumiherbsoditibali", "browser_assisted_public_observation", "High", "Main BHOB Instagram account", "Confirmed"],
    ["BHOB", "Client", "Instagram Bumi Herbs", "https://www.instagram.com/bumiherbs.official/", "bumiherbs.official", "browser_assisted_public_observation", "High", "Bumi Herbs category account", "Confirmed"],
    ["BHOB", "Client", "Instagram Oditi Bali", "https://www.instagram.com/oditibali.official/", "oditibali.official", "browser_assisted_public_observation", "High", "Oditi Bali category account", "Confirmed"],
    ["BHOB", "Client", "TikTok", "https://www.tiktok.com/@bumiherbsoditibali", "@bumiherbsoditibali", "browser_assisted_public_observation", "Medium", "Public profile observation only", "Confirmed"],
    ["BHOB", "Client", "Shopee", "https://shopee.co.id/bumiherbs.oditibali", "bumiherbs.oditibali", "semi_manual_observation", "Medium", "Treat as semi-manual because product/review access may be login-gated or CAPTCHA-protected", "Confirmed"],
    ["BHOB", "Client", "Tokopedia", "https://www.tokopedia.com/bhob", "bhob", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
    ["Sensatia Botanicals", "Competitor", "Website", "https://www.sensatia.com/", "sensatia.com", "robots_checked_website_scrape", "High", "Premium Bali-rooted wellness benchmark", "Confirmed"],
    ["Sensatia Botanicals", "Competitor", "Instagram", "https://www.instagram.com/sensatiabotanicals/", "sensatiabotanicals", "browser_assisted_public_observation", "High", "Public profile observation only", "Confirmed"],
    ["Sensatia Botanicals", "Competitor", "TikTok", "https://www.tiktok.com/@sensatiabotanicals", "@sensatiabotanicals", "browser_assisted_public_observation", "Medium", "Public profile observation only", "Confirmed"],
    ["Sensatia Botanicals", "Competitor", "Shopee", "https://shopee.co.id/sensatiabotanicals", "sensatiabotanicals", "semi_manual_observation", "Medium", "Treat as semi-manual because product/review access may be login-gated or CAPTCHA-protected", "Confirmed"],
    ["Sensatia Botanicals", "Competitor", "Tokopedia", "https://www.tokopedia.com/sensatia", "sensatia", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
    ["Utama Spice", "Competitor", "Website", "https://utamaspicebali.com/", "utamaspicebali.com", "robots_checked_website_scrape", "High", "Herbal/sustainability authenticity benchmark", "Confirmed"],
    ["Utama Spice", "Competitor", "Instagram", "https://www.instagram.com/utamaspice/", "utamaspice", "browser_assisted_public_observation", "High", "Public profile observation only; website embeds public Instagram feed snippets", "Confirmed"],
    ["Utama Spice", "Competitor", "TikTok", "https://www.tiktok.com/@utamaspice", "@utamaspice", "browser_assisted_public_observation", "Medium", "Public profile observation only", "Confirmed"],
    ["Utama Spice", "Competitor", "Shopee", "https://shopee.co.id/utamaspice", "utamaspice", "low_priority_semi_manual_observation", "Low", "User note: appears inactive or empty", "Confirmed"],
    ["Utama Spice", "Competitor", "Tokopedia", "https://www.tokopedia.com/utamaspice", "utamaspice", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
    ["The Body Shop Indonesia", "Competitor", "Website", "https://www.thebodyshop.co.id/", "thebodyshop.co.id", "robots_checked_website_scrape", "Medium", "High-frequency Indonesian engagement benchmark", "Confirmed"],
    ["The Body Shop Indonesia", "Competitor", "Instagram", "https://www.instagram.com/thebodyshopindo/", "thebodyshopindo", "browser_assisted_public_observation", "High", "Public profile observation only", "Confirmed"],
    ["The Body Shop Indonesia", "Competitor", "TikTok", "https://www.tiktok.com/@thebodyshopindo", "@thebodyshopindo", "browser_assisted_public_observation", "High", "Public profile observation only", "Confirmed"],
    ["The Body Shop Indonesia", "Competitor", "Shopee", "https://shopee.co.id/thebodyshopofficial", "thebodyshopofficial", "semi_manual_observation", "Medium", "Treat as semi-manual because product/review access may be login-gated or CAPTCHA-protected", "Confirmed"],
    ["The Body Shop Indonesia", "Competitor", "Tokopedia", "https://www.tokopedia.com/tbs-official", "tbs-official", "public_shop_observation", "High", "Public shop metadata and reviews where accessible", "Confirmed"],
], columns=["brand", "role", "platform", "source_url", "handle_or_query", "collection_method", "priority", "notes", "status"])

source_registry
"""),
    code("""
client_context_facts = pd.DataFrame([
    ["Offline traction", "70+ retail outlets", "Client context", "Observed fact"],
    ["Channel mix", "85%+ sales from offline retail", "Client context", "Observed fact"],
    ["Customer base", "Predominantly expatriate; sensitive to noisy promotional communication", "Client context", "Observed fact"],
    ["Digital issue", "Fragmented Instagram ecosystem across four accounts", "Client context", "Observed fact"],
    ["Content issue", "Inconsistent posting despite organic reach potential", "Client context", "Observed fact"],
    ["Paid media", "Zero paid ads historically", "Client context", "Observed fact"],
    ["Manufacturing credibility", "BPOM CPOTB and CPKB certification", "Client context", "Trust asset"],
    ["Certification", "Halal certification and 15 certified SKUs", "Client context", "Trust asset"],
    ["Supply chain", "Direct farmer partnerships across Bali regencies", "Client context", "Trust asset"],
    ["Institutional credibility", "Osaka World Expo 2025, Bayer Foundation WEA Top 30, BCA Bangga Lokal, G20 2022, Trade Expo Indonesia", "Client context", "Trust asset"],
    ["Strategic constraint", "Avoid Jakarta-style, noisy promotional repositioning", "Client context", "Strategic interpretation"],
], columns=["fact_area", "fact", "source", "fact_or_interpretation"])

client_context_facts
"""),
    code("""
CONTENT_KEYWORDS = {
    "ingredient_education": ["ingredient", "ingredients", "bahan", "herb", "herbal", "botanical", "mugwort", "beluntas", "seaweed", "rosella", "turmeric", "kunyit", "jahe", "chai", "simplisia", "antioxidant", "anti-inflammatory"],
    "certification_safety": ["bpom", "halal", "certified", "certification", "cpotb", "cpkb", "safe", "aman", "sensitive", "sensitif", "dermatitis", "eczema", "psoriasis"],
    "farmer_sustainability": ["farmer", "petani", "sourcing", "sourced", "fair trade", "sustainable", "sustainability", "eco", "traceability", "local", "bali", "regency", "solar drying"],
    "wellness_lifestyle": ["wellness", "mindful", "ritual", "routine", "calm", "balance", "self care", "healthy living", "natural lifestyle", "holistic"],
    "product_howto": ["how to", "cara", "gunakan", "use", "routine", "dosage", "apply", "brew", "drink", "wash", "scrub", "mask"],
    "retail_availability": ["where to buy", "store", "available", "tersedia", "beli", "checkout", "link", "shopee", "tokopedia", "pepito", "sarinah", "growell", "sesa", "bintang"],
    "institutional_credibility": ["world expo", "osaka", "bayer", "bca", "bangga lokal", "g20", "trade expo", "award", "recognition", "featured"],
    "testimonial_ugc": ["review", "testimonial", "customer", "before after", "ugc", "repurchase", "repeat", "beli lagi", "langganan"],
    "promotion": ["promo", "discount", "diskon", "sale", "voucher", "gratis", "flash sale", "bundle", "limited", "buy now"],
}

COMMENT_REVIEW_KEYWORDS = {
    "purchase_intent": ["harga", "price", "beli", "buy", "where", "dimana", "mana", "link", "checkout", "stock", "ready", "order", "how to buy"],
    "safety_skin_sensitivity": ["aman", "safe", "sensitif", "sensitive", "eczema", "psoriasis", "dermatitis", "gatal", "itchy", "alergi", "allergy", "anak", "kids", "pregnant", "hamil"],
    "effectiveness": ["works", "work", "efektif", "ampuh", "hasil", "result", "cocok", "helped", "membaik", "glowing", "heal"],
    "scent_texture": ["wangi", "bau", "smell", "scent", "aroma", "rasa", "taste", "texture", "tekstur", "lengket", "sticky", "soft", "lembut"],
    "authenticity_origin": ["authentic", "asli", "natural", "herbal", "organic", "organik", "bali", "local", "petani", "farmer", "real"],
    "price_value": ["mahal", "expensive", "murah", "worth", "worth it", "value", "harga", "diskon", "promo"],
    "repeat_purchase": ["repurchase", "repeat", "beli lagi", "langganan", "second", "third", "again", "reorder"],
    "shipping_packaging": ["shipping", "delivery", "pengiriman", "packing", "packaging", "bocor", "leak", "rusak", "damage", "cepat", "fast"],
    "skepticism": ["real", "bener", "serius", "hoax", "claim", "overclaim", "does it work", "is it safe", "before after"],
}


def normalize_text(text):
    if pd.isna(text):
        return ""
    return re.sub(r"\\s+", " ", str(text).lower()).strip()


def tag_text(text, keyword_map):
    normalized = normalize_text(text)
    tags = []
    for tag, keywords in keyword_map.items():
        if any(keyword.lower() in normalized for keyword in keywords):
            tags.append(tag)
    return "; ".join(tags)
"""),
    md("""
## Public Website Collection

This section checks robots.txt before collecting a small, rate-limited sample of public website pages. Use it for official websites only, not social platforms or marketplaces.
"""),
    code("""
def robots_url_for(url):
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}/robots.txt"


def can_fetch_url(url, user_agent=USER_AGENT):
    rp = robotparser.RobotFileParser()
    rp.set_url(robots_url_for(url))
    try:
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception as exc:
        return False


def extract_page_observation(brand, url):
    allowed = can_fetch_url(url)
    row = {
        "brand": brand,
        "url": url,
        "scrape_allowed": allowed,
        "title": "",
        "meta_description": "",
        "h1_h2_headings": "",
        "detected_trust_signals": "",
        "detected_claim_themes": "",
        "observed_fact_notes": "",
        "interpretation_notes": "",
        "scrape_timestamp": dt.datetime.utcnow().isoformat(timespec="seconds") + "Z",
    }
    if not allowed:
        row["observed_fact_notes"] = "robots.txt did not allow fetch or could not be checked"
        return row

    try:
        time.sleep(REQUEST_DELAY_SECONDS)
        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
        response.raise_for_status()
    except Exception as exc:
        row["observed_fact_notes"] = f"request_failed: {type(exc).__name__}: {exc}"
        return row

    soup = BeautifulSoup(response.text, "html.parser")
    for element in soup(["script", "style", "noscript"]):
        element.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    meta = soup.find("meta", attrs={"name": "description"})
    meta_description = meta.get("content", "") if meta else ""
    headings = [h.get_text(" ", strip=True) for h in soup.find_all(["h1", "h2"])][:20]
    text = soup.get_text(" ", strip=True)

    row["title"] = title
    row["meta_description"] = meta_description
    row["h1_h2_headings"] = " | ".join(headings)
    row["detected_trust_signals"] = tag_text(" ".join([title, meta_description, text[:5000]]), CONTENT_KEYWORDS)
    row["detected_claim_themes"] = tag_text(" ".join([title, meta_description, text[:5000]]), CONTENT_KEYWORDS)
    row["observed_fact_notes"] = f"Fetched {len(response.text)} characters from public page"
    return row


website_sources = source_registry[(source_registry["platform"] == "Website") & (source_registry["source_url"].str.len() > 0)]
website_observations = pd.DataFrame([
    extract_page_observation(row.brand, row.source_url)
    for row in website_sources.itertuples(index=False)
])

website_observations
"""),
    md("""
## Manual and Official Export Templates

Use these templates for Instagram, TikTok, Shopee and Tokopedia. This keeps the workflow compliant while still producing structured evidence.

Recommended minimum sample:

- Instagram: 300-400 total public posts from the last 4-6 months across priority accounts.
- TikTok: last 20 videos per active brand account/search, plus high-view outliers.
- Marketplace: 30-50 recent reviews per priority product/category where public and accessible.
- Comments: 200-250 visible comments from selected posts/videos, anonymized where possible.
"""),
    code("""
raw_social_posts_columns = [
    "record_type", "brand", "platform", "account", "post_url", "post_date", "post_type", "caption",
    "likes", "comments", "views", "saves", "shares", "content_pillars", "visual_style", "cta_type",
    "observed_fact_notes", "interpretation_notes"
]
raw_comments_reviews_columns = [
    "record_type", "brand", "platform", "source_url", "product_or_post", "date", "rating", "text",
    "themes", "sentiment", "purchase_stage", "observed_fact_notes", "interpretation_notes"
]

raw_social_posts = pd.DataFrame([
    ["collection_target", "BHOB", "Instagram", "bumiherbsoditibali", "https://www.instagram.com/bumiherbsoditibali/", "", "manual_target", "Collect 40-55 public posts from the last 4-6 months for the umbrella account as part of BHOB's 90-125 post sample.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
    ["collection_target", "BHOB", "Instagram", "bumiherbs.official", "https://www.instagram.com/bumiherbs.official/", "", "manual_target", "Collect 25-35 public posts from the last 4-6 months for the Bumi Herbs category account.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
    ["collection_target", "BHOB", "Instagram", "oditibali.official", "https://www.instagram.com/oditibali.official/", "", "manual_target", "Collect 25-35 public posts from the last 4-6 months for the Oditi Bali category account.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
    ["collection_target", "Sensatia Botanicals", "Instagram", "sensatiabotanicals", "https://www.instagram.com/sensatiabotanicals/", "", "manual_target", "Collect 70-90 public posts from the last 4-6 months for post-level benchmark coding.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
    ["collection_target", "Utama Spice", "Instagram", "utamaspice", "https://www.instagram.com/utamaspice/", "", "manual_target", "Collect 70-90 public posts from the last 4-6 months for post-level benchmark coding.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
    ["collection_target", "The Body Shop Indonesia", "Instagram", "thebodyshopindo", "https://www.instagram.com/thebodyshopindo/", "", "manual_target", "Collect 70-90 public posts from the last 4-6 months for post-level benchmark coding.", "", "", "", "", "", "", "", "", "Browser-assisted/manual capture required; direct fetch did not expose structured post data.", "Replace this target row with observed post-level rows before engagement analysis."],
], columns=raw_social_posts_columns)

raw_comments_reviews = pd.DataFrame([
    ["marketplace_metadata", "BHOB", "Tokopedia", "https://www.tokopedia.com/bhob/product", "Shop product-list metadata", "2026-05-15", 5.0, "Shop-level public metadata only: rating 5.0 (29) and 211 sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
    ["marketplace_metadata", "BHOB", "Tokopedia", "https://www.tokopedia.com/bhob/review", "Shop review-summary metadata", "2026-05-15", 5.0, "Review summary metadata only: 29 ratings, 6 reviews, and 100% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
    ["marketplace_metadata", "Sensatia Botanicals", "Tokopedia", "https://www.tokopedia.com/sensatia/product", "Shop product-list metadata", "2026-05-15", 5.0, "Shop-level public metadata only: rating 5.0 (105.5k shown) and 360k sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
    ["marketplace_metadata", "Sensatia Botanicals", "Tokopedia", "https://www.tokopedia.com/sensatia/review", "Shop review-summary metadata", "2026-05-15", 5.0, "Review summary metadata only: 105592 ratings, 20812 reviews, and 99% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
    ["marketplace_metadata", "Utama Spice", "Tokopedia", "https://www.tokopedia.com/utamaspice/product", "Shop product-list metadata", "2026-05-15", 4.9, "Shop-level public metadata only: rating 4.9 (10.3k shown) and 43k sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
    ["marketplace_metadata", "Utama Spice", "Tokopedia", "https://www.tokopedia.com/utamaspice/review", "Shop review-summary metadata", "2026-05-15", 4.9, "Review summary metadata only: 10320 ratings, 2442 reviews, and 98% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
    ["marketplace_metadata", "The Body Shop Indonesia", "Tokopedia", "https://www.tokopedia.com/tbs-official/product", "Shop product-list metadata", "2026-05-15", 4.9, "Shop-level public metadata only: rating 4.9 (279.2k shown) and 881k sold. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia product page; this is not a customer review.", "Use as scale/social-proof metadata only; do not code as review sentiment."],
    ["marketplace_metadata", "The Body Shop Indonesia", "Tokopedia", "https://www.tokopedia.com/tbs-official/review", "Shop review-summary metadata", "2026-05-15", 4.9, "Review summary metadata only: 279211 ratings, 49655 reviews, and 98% buyer satisfaction. No individual review text exposed in static fetch.", "marketplace_social_proof", "positive_summary", "post_purchase_proxy", "Fetched public Tokopedia review-summary page; this is not individual review text.", "Use as review-volume metadata only; collect individual review bodies manually if public and accessible."],
    ["collection_target", "BHOB", "Instagram", "https://www.instagram.com/bumiherbsoditibali/; https://www.instagram.com/bumiherbs.official/; https://www.instagram.com/oditibali.official/", "Visible comments on selected BHOB posts", "", "", "Collect 50-60 visible public comments from selected BHOB posts across the three BHOB Instagram accounts; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
    ["collection_target", "Sensatia Botanicals", "Instagram", "https://www.instagram.com/sensatiabotanicals/", "Visible comments on selected Sensatia posts", "", "", "Collect 50-65 visible public comments from selected high-engagement or notable posts in the last 4-6 months; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
    ["collection_target", "Utama Spice", "Instagram", "https://www.instagram.com/utamaspice/", "Visible comments on selected Utama Spice posts", "", "", "Collect 50-65 visible public comments from selected high-engagement or notable posts in the last 4-6 months; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
    ["collection_target", "The Body Shop Indonesia", "Instagram", "https://www.instagram.com/thebodyshopindo/", "Visible comments on selected The Body Shop Indonesia posts", "", "", "Collect 50-65 visible public comments from selected high-engagement or notable posts in the last 4-6 months; anonymize text/themes and avoid unnecessary identifiers.", "collection_target", "", "pre_purchase_or_post_purchase", "Browser-assisted/manual capture required; direct fetch did not expose structured comments.", "Target contributes to the 200-250 coded comment threshold."],
    ["collection_target", "BHOB", "Marketplace", "https://www.tokopedia.com/bhob/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
    ["collection_target", "Sensatia Botanicals", "Marketplace", "https://www.tokopedia.com/sensatia/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
    ["collection_target", "Utama Spice", "Marketplace", "https://www.tokopedia.com/utamaspice/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
    ["collection_target", "The Body Shop Indonesia", "Marketplace", "https://www.tokopedia.com/tbs-official/review", "Priority public product reviews", "", "", "Collect accessible individual review text manually or from permitted export only; do not bypass login, CAPTCHA, or anti-bot controls.", "collection_target", "", "post_purchase", "Static Tokopedia fetch exposed summary metadata but not individual review bodies.", "Target contributes to the 50-100 coded marketplace review threshold."],
], columns=raw_comments_reviews_columns)

social_template_path = INPUT_DIR / "raw_social_posts_template.csv"
comments_reviews_template_path = INPUT_DIR / "raw_comments_reviews_template.csv"
raw_social_posts.to_csv(social_template_path, index=False)
raw_comments_reviews.to_csv(comments_reviews_template_path, index=False)

print(f"Created: {social_template_path}")
print(f"Created: {comments_reviews_template_path}")
"""),
    code("""
def load_optional_csv(path, columns):
    path = Path(path)
    if not path.exists():
        return pd.DataFrame(columns=columns)
    df = pd.read_csv(path)
    for col in columns:
        if col not in df.columns:
            df[col] = pd.NA
    return df[columns]


# After filling templates, upload them into /content/bhob_inputs/ and rerun this cell.
raw_social_posts = load_optional_csv(INPUT_DIR / "raw_social_posts_filled.csv", raw_social_posts_columns)
raw_comments_reviews = load_optional_csv(INPUT_DIR / "raw_comments_reviews_filled.csv", raw_comments_reviews_columns)

raw_social_posts["content_pillars"] = raw_social_posts.apply(
    lambda row: row["content_pillars"] if pd.notna(row.get("content_pillars")) and str(row.get("content_pillars")).strip() else tag_text(row.get("caption", ""), CONTENT_KEYWORDS),
    axis=1,
) if len(raw_social_posts) else pd.Series(dtype="object")

raw_comments_reviews["themes"] = raw_comments_reviews.apply(
    lambda row: row["themes"] if pd.notna(row.get("themes")) and str(row.get("themes")).strip() else tag_text(row.get("text", ""), COMMENT_REVIEW_KEYWORDS),
    axis=1,
) if len(raw_comments_reviews) else pd.Series(dtype="object")

display(raw_social_posts.head())
display(raw_comments_reviews.head())
"""),
    code("""
content_taxonomy = pd.DataFrame([
    ["Ingredient education", "Explains herb, active ingredient, benefit mechanism and safe use", "What is this ingredient and why should I trust it?", "Carousel explainer, reel voiceover, FAQ card", "saves, shares, comments asking use/safety", "Very high", "Avoid medical overclaims"],
    ["Farmer and origin traceability", "Shows direct sourcing, Bali regencies, simplisia, drying and quality process", "Is this authentic or just Bali aesthetic?", "Farmer mini-documentary, sourcing map, process reel", "comments on authenticity, shares, profile visits", "Very high", "Avoid poverty/aesthetic extraction"],
    ["Certification and safety proof", "BPOM CPOTB/CPKB, halal, certified SKUs, quality process", "Is it safe, legal and credible?", "Proof card, behind-the-scenes production, FAQ", "comments about BPOM/halal/sensitive skin", "Very high", "Avoid making posts feel bureaucratic"],
    ["Product ritual and how-to", "Shows how to use tea, soap, balm, shampoo, mask or wash in daily routine", "How do I use it and when?", "Routine reel, shelf-to-use demo, sensitive-skin routine", "views, saves, purchase-intent comments", "High", "Avoid generic influencer routine"],
    ["Wellness lifestyle framing", "Positions product inside calm, mindful, Bali-rooted living", "Does this fit my identity/lifestyle?", "Morning ritual, travel wellness, family-sensitive care", "watch time, shares, emotional comments", "High", "Avoid vague wellness aesthetic without proof"],
    ["Retail availability and discovery", "Shows where to buy offline/online and how to reorder", "Where can I buy it?", "Store locator post, marketplace link explainer, retail shelf proof", "comments asking location, link clicks", "Very high", "Avoid hard-sell captions"],
    ["Institutional credibility", "Turns awards, expos and recognition into digestible trust proof", "Who else trusts this brand?", "World Expo story, BCA/Bayer/G20 credibility timeline", "saves, comments, profile visits", "Very high", "Avoid bragging without customer relevance"],
    ["Testimonials and UGC", "Uses reviews, repeat purchase language and customer routines", "Do real people like me use it?", "Review card, customer quote, repost with consent", "comments, saves, DM inquiries", "High", "Avoid collecting personal data unnecessarily"],
    ["Founder/community narrative", "Humanizes women-led team, farmer partners and mission", "Who is behind this and what do they stand for?", "Founder note, small-team production story, community event", "comments, shares, trust language", "Medium-high", "Avoid overexposing founders if capacity is low"],
    ["Promotion", "Discounts, bundles, campaign mechanics, live shopping", "Is there a deal now?", "Bundle card, limited offer, marketplace campaign", "conversion, comments, voucher clicks", "Selective only", "High risk if too frequent/noisy"],
], columns=["content_pillar", "definition", "customer_question", "example_formats", "metrics_to_track", "bhob_fit", "risk_notes"])

content_taxonomy
"""),
    code("""
trust_signal_framework = pd.DataFrame([
    ["BPOM CPOTB and CPKB", "Turns herbal/natural claims into regulated manufacturing credibility", "Certificate mention, production process, SKU proof", "Dual BPOM-certified small Bali manufacturer", "Simple proof cards and production BTS", "Too technical if not translated to consumer benefit"],
    ["Halal certification", "Reduces purchase anxiety for Indonesian local consumers", "Halal logo, FAQ, product page proof", "Halal certification", "Halal-safe care/tea captions", "Token logo use without context"],
    ["15 certified SKUs", "Signals product seriousness beyond handmade hobby brand", "SKU list, product page certification references", "15 certified SKUs", "Certified product lineup carousel", "Overcrowded catalogue posts"],
    ["70+ retail outlets", "Offline presence becomes digital social proof", "Store list, shelf images, retailer logos if permitted", "Premium supermarkets and organic stores", "Where-to-buy map and retail proof", "Retail logo usage without permission"],
    ["Direct farmer partnerships", "Supports authenticity, traceability and sustainability", "Sourcing stories, partner regions, ingredient journey", "Bali farmer network", "Farm-to-formulation stories", "Romanticized claims without specifics"],
    ["Institutional recognition", "Third-party proof without paid ads", "Expo/award references and dates", "World Expo, Bayer, BCA, G20, Trade Expo", "Credibility timeline", "Bragging tone if not tied to customer benefit"],
    ["Repeat purchase language", "Shows post-purchase satisfaction and habit formation", "Marketplace reviews, customer quotes", "Strong offline repeat purchases", "Review cards and reorder reminders", "Using quotes without consent if identifiable"],
    ["Low-noise communication", "Preserves existing expatriate and premium trust", "Cadence quality, non-aggressive CTAs", "Existing customer sensitivity", "Quiet authority editorial calendar", "Underposting or unclear purchase path"],
], columns=["trust_signal", "why_it_matters", "evidence_to_collect", "bhob_asset", "best_content_translation", "risk_if_overused"])

trust_signal_framework
"""),
    code("""
def split_tags(value):
    if pd.isna(value) or not str(value).strip():
        return []
    return [tag.strip() for tag in str(value).replace(",", ";").split(";") if tag.strip()]


def analysis_rows(df):
    if df.empty or "record_type" not in df.columns:
        return df.copy()
    excluded = df["record_type"].astype(str).str.lower().str.contains("collection_target|metadata", na=False)
    return df.loc[~excluded].copy()


def engagement_patterns(posts):
    posts = analysis_rows(posts)
    if posts.empty:
        return pd.DataFrame(columns=["brand", "platform", "content_pillar", "post_count", "median_likes", "median_comments", "median_views", "engagement_proxy", "interpretation"])
    rows = []
    numeric = posts.copy()
    for col in ["likes", "comments", "views", "saves", "shares"]:
        numeric[col] = pd.to_numeric(numeric[col], errors="coerce")
    for _, row in numeric.iterrows():
        tags = split_tags(row.get("content_pillars", "")) or ["uncoded"]
        for tag in tags:
            rows.append({
                "brand": row.get("brand"),
                "platform": row.get("platform"),
                "content_pillar": tag,
                "likes": row.get("likes"),
                "comments": row.get("comments"),
                "views": row.get("views"),
            })
    exploded = pd.DataFrame(rows)
    grouped = exploded.groupby(["brand", "platform", "content_pillar"], dropna=False).agg(
        post_count=("content_pillar", "size"),
        median_likes=("likes", "median"),
        median_comments=("comments", "median"),
        median_views=("views", "median"),
    ).reset_index()
    grouped["engagement_proxy"] = grouped["median_likes"].fillna(0) + grouped["median_comments"].fillna(0) * 3
    grouped["interpretation"] = grouped.apply(
        lambda r: "High comment intensity" if r["median_comments"] and r["median_comments"] >= 20 else "Needs more evidence",
        axis=1,
    )
    return grouped.sort_values(["brand", "engagement_proxy"], ascending=[True, False])


def theme_frequency(comments_reviews):
    comments_reviews = analysis_rows(comments_reviews)
    if comments_reviews.empty:
        return pd.DataFrame(columns=["brand", "platform", "theme", "mentions", "avg_rating", "strategic_read"])
    rows = []
    temp = comments_reviews.copy()
    temp["rating"] = pd.to_numeric(temp["rating"], errors="coerce")
    for _, row in temp.iterrows():
        tags = split_tags(row.get("themes", "")) or ["uncoded"]
        for tag in tags:
            rows.append({"brand": row.get("brand"), "platform": row.get("platform"), "theme": tag, "rating": row.get("rating")})
    exploded = pd.DataFrame(rows)
    grouped = exploded.groupby(["brand", "platform", "theme"], dropna=False).agg(
        mentions=("theme", "size"),
        avg_rating=("rating", "mean"),
    ).reset_index()
    grouped["strategic_read"] = grouped["theme"].map({
        "purchase_intent": "Clarify where/how to buy",
        "safety_skin_sensitivity": "Prioritize safety proof and sensitive-skin FAQ",
        "effectiveness": "Translate real use outcomes into claims-safe proof",
        "price_value": "Justify premium through quality and certification",
        "repeat_purchase": "Convert loyalty into anonymized proof",
        "shipping_packaging": "Improve marketplace trust and PDP clarity",
    }).fillna("Review comments manually")
    return grouped.sort_values(["brand", "mentions"], ascending=[True, False])


engagement_pattern_analysis = engagement_patterns(raw_social_posts)
comment_review_theme_frequency = theme_frequency(raw_comments_reviews)

display(engagement_pattern_analysis.head(20))
display(comment_review_theme_frequency.head(20))
"""),
    code("""
def build_competitor_benchmark(posts, comments_reviews, website_obs):
    posts = analysis_rows(posts)
    comments_reviews = analysis_rows(comments_reviews)
    base = pd.DataFrame([
        ["Sensatia Botanicals", "Premium Bali-rooted wellness", "Visual consistency, product education, ingredient credibility, retail/export trust", "Ingredient storytelling and premium product education", "Over-polished luxury language could make BHOB feel less grounded"],
        ["Utama Spice", "Herbal and sustainability-led authenticity", "Botanical education, natural remedy framing, Bali authenticity", "Farmer/ingredient/process education", "Unsupported herbal claims or overclaiming benefits"],
        ["The Body Shop Indonesia", "High-frequency Indonesian digital engagement", "Cadence, offers, local language, campaign rhythm, social proof", "Selective Q&A formats and comment prompts", "High-noise promo cadence may clash with BHOB positioning"],
    ], columns=["brand", "benchmark_role", "patterns_to_observe", "likely_transferable_to_bhob", "risk_for_bhob"])

    if posts.empty:
        base["post_count_observed"] = 0
        base["top_observed_content_pillars"] = "Needs manual/official export data"
    else:
        post_summary = posts.groupby("brand").agg(post_count_observed=("post_url", "count")).reset_index()
        pillar_summary = posts.groupby("brand")["content_pillars"].apply(lambda s: "; ".join(pd.Series("; ".join(s.dropna().astype(str)).split(";")).str.strip().value_counts().head(5).index)).reset_index(name="top_observed_content_pillars")
        base = base.merge(post_summary, on="brand", how="left").merge(pillar_summary, on="brand", how="left")

    if comments_reviews.empty:
        base["top_comment_review_themes"] = "Needs comment/review sample"
    else:
        theme_summary = comment_review_theme_frequency.groupby("brand")["theme"].apply(lambda s: "; ".join(s.head(5))).reset_index(name="top_comment_review_themes")
        base = base.merge(theme_summary, on="brand", how="left")

    if website_obs.empty:
        base["website_trust_signals"] = "Not collected"
    else:
        web_summary = website_obs.groupby("brand")["detected_trust_signals"].apply(lambda s: "; ".join(sorted(set("; ".join(s.dropna().astype(str)).split("; "))))).reset_index(name="website_trust_signals")
        base = base.merge(web_summary, on="brand", how="left")

    return base.fillna("Needs evidence")


competitor_benchmark = build_competitor_benchmark(raw_social_posts, raw_comments_reviews, website_observations)
competitor_benchmark
"""),
    code("""
bhob_gap_assessment = pd.DataFrame([
    ["Account fragmentation", "Four Instagram accounts split awareness across umbrella and product brands", "Audience lacks one clear point of reference", "Make @bumiherbsoditibali the discovery/trust hub; define product accounts by category role", "High", "Follower overlap, post frequency, engagement by account"],
    ["Inconsistent cadence", "Posting happens in active and quiet periods", "Algorithmic reach and customer memory weaken", "Adopt a low-noise but reliable cadence, e.g. 3 high-quality posts/week across ecosystem", "High", "Last 90 days post dates and engagement"],
    ["Offline proof not translated digitally", "70+ outlets and institutional credibility are not always obvious online", "New local consumers cannot see why BHOB is trustworthy", "Turn retail, certification and awards into recurring proof points", "High", "Profile audit and content coding"],
    ["Customer journey clarity", "Discovery, trust and purchase path across IG, website and marketplace may be unclear", "Interested users may ask where to buy or drop off", "Add clear link architecture, store locator, marketplace/product link mapping", "High", "Bio links, website paths, marketplace URLs"],
    ["Local Indonesian relevance", "Existing base is expatriate; local market needs more education and safety proof", "Over-localizing too aggressively may alienate premium base", "Use bilingual calm education instead of loud promo localization", "Medium-high", "Comment language, local FAQ, marketplace review themes"],
    ["Review intelligence", "Offline repeat purchase is strong but not converted into digital proof", "Brand misses authentic social proof and unmet need signals", "Monitor reviews/comments monthly and convert anonymized patterns into content", "Medium", "Marketplace and comment samples"],
], columns=["area", "observed_context", "strategic_risk", "recommended_decision", "priority", "evidence_needed"])

high_performing_formats = pd.DataFrame([
    ["Ingredient explainer carousel", "Education-led natural brands often use simple ingredient-benefit structures", "Explain mugwort, beluntas, seaweed, rosella, turmeric, chai ingredients with safe-use framing", "Answers safety/effectiveness concerns before purchase", "1 per week", "No disease cure claims", "Saves, shares, comments asking usage"],
    ["Farmer-to-formulation reel", "Authenticity brands show origin and process", "Show Bali sourcing, simplisia, solar drying, in-house processing", "Differentiates from white-label/reseller brands", "2 per month", "Avoid exploiting farmer imagery", "Comments about authenticity and origin"],
    ["Quiet proof card", "Trust-building brands simplify certifications and awards", "BPOM CPOTB/CPKB, halal, 15 certified SKUs, World Expo/Bayer/BCA/G20 proof", "Converts institutional credibility into consumer trust", "1 per week", "Tie proof to customer benefit", "Profile visits, saves, DMs"],
    ["Sensitive-skin Q&A reel", "Beauty/wellness comments often ask safety, skin type and use case questions", "Answer 'safe for sensitive skin?', 'how often?', 'for kids/elderly?'", "Directly maps to Oditi and Marsh & Mugs needs", "1 per week", "Avoid medical certainty", "Question comments and saves"],
    ["Where-to-buy/store locator post", "Consumers often need availability clarity", "Map Pepito, Bintang, Sesa, Growell, Sarinah, website and marketplace", "Bridges offline strength to digital conversion", "2 per month", "Keep low-noise, utility-first", "Link clicks and location comments"],
    ["Anonymized review theme card", "UGC/reviews create trust without hard selling", "Use review phrases around scent, texture, repeat buying, effectiveness after removing identifiers", "Uses real customer language", "2 per month", "Do not expose personal identifiers", "Comments, shares, purchase intent"],
], columns=["format", "competitor_pattern_to_observe", "bhob_adaptation", "why_it_can_work", "suggested_cadence", "risk_guardrail", "evidence_to_validate"])

display(bhob_gap_assessment)
display(high_performing_formats)
"""),
    code("""
customer_theme_map = pd.DataFrame([
    ["purchase_intent", "Asks price, where to buy, stock, link or use instructions", "harga, beli, dimana, link, checkout, stock", "Pre-purchase", "Make path to purchase clearer", "Store locator and marketplace link posts"],
    ["safety_skin_sensitivity", "Asks about safety for sensitive skin, children, elderly, pregnancy, allergy", "aman, sensitif, eczema, gatal, alergi, anak, ibu hamil", "Pre/post-purchase", "Safety proof is a key trust driver", "BPOM/halal/sensitive-skin FAQ"],
    ["effectiveness", "Reports whether product works or asks if it works", "works, efektif, ampuh, cocok, hasil", "Pre/post-purchase", "Claims must be supported by real use language", "Review-led benefit posts"],
    ["scent_texture", "Mentions smell, taste, texture, absorption or sensory experience", "wangi, bau, rasa, tekstur, lengket, lembut", "Post-purchase", "Sensory details drive satisfaction/disappointment", "Product ritual demos and review cards"],
    ["authenticity_origin", "Mentions natural, Bali, herbal, original, farmer, local", "natural, herbal, Bali, asli, organik, petani", "Pre/post-purchase", "Origin can differentiate BHOB", "Farmer-to-formulation stories"],
    ["price_value", "Mentions expensive, worth it, discount, bundle, value", "mahal, worth, murah, diskon, promo, value", "Pre/post-purchase", "Premium requires proof, not constant discount", "Explain quality, certifications and dosage/value"],
    ["repeat_purchase", "Mentions repurchase, subscription, loyal usage", "repurchase, beli lagi, langganan, repeat", "Post-purchase", "Repeat buying is strong social proof", "Anonymized repeat-purchase proof"],
    ["shipping_packaging", "Mentions delivery speed, damage, packaging, leaks", "pengiriman, packing, bocor, rusak, cepat", "Post-purchase", "Operational details affect marketplace trust", "Marketplace PDP and packaging FAQ"],
], columns=["theme", "definition", "example_keywords", "pre_purchase_or_post_purchase", "strategic_implication", "bhob_content_response"])

continuous_monitoring = pd.DataFrame([
    ["Instagram post benchmark", "BHOB + 3 competitors", "Weekly", "Last 10-20 posts/account", "post type, caption pillar, likes, comments, views, date", "Which content types create engagement without noisy posting"],
    ["Instagram comment themes", "Selected high/low performing posts", "Weekly", "Top/recent 20-50 comments/post where visible", "purchase intent, safety questions, price sensitivity, social proof", "What consumers need before trusting and buying"],
    ["TikTok short-form benchmark", "Competitor public videos/search", "Weekly", "Top 10 recent relevant videos/brand", "hook, structure, trend use, views, comments, questions", "Which short-form formats can be adapted quietly"],
    ["Marketplace reviews", "Shopee/Tokopedia product pages", "Monthly", "30-50 recent reviews/product or category", "rating, review theme, disappointment triggers, repeat purchase", "Post-purchase needs versus brand promise"],
    ["Website trust audit", "Official websites", "Monthly", "Core pages only", "trust signals, ingredient claims, store locator, product education", "Discoverability and proof-point improvements"],
    ["BHOB customer journey audit", "IG bio, link-in-bio, website, marketplace", "Monthly", "All active purchase paths", "click path clarity, duplicate messaging, broken links", "Reduce drop-off from discovery to purchase"],
], columns=["monitoring_area", "source", "frequency", "sample_size", "metrics_or_tags", "decision_supported"])

recommendation_prioritization = pd.DataFrame([
    ["Define account roles before increasing content volume", "STP and digital strategy", "High", "Medium", "Low", "P1", "Fixes fragmentation while preserving low-noise positioning"],
    ["Use @bumiherbsoditibali as umbrella discovery and trust hub", "Digital strategy", "High", "Medium", "Low", "P1", "Creates a clear customer reference point for BHOB credibility"],
    ["Convert offline proof into recurring digital proof points", "Digital strategy", "High", "Low", "Low", "P1", "Uses existing assets: retail outlets, BPOM, halal, awards, farmers"],
    ["Build bilingual educational content for Indonesian consumers", "STP and content strategy", "High", "Medium", "Medium", "P1", "Educates locals without abandoning expatriate audience"],
    ["Create a monthly review/comment intelligence loop", "Marketplace/customer assessment", "Medium-high", "Low", "Low", "P2", "Turns real customer language into content and product insights"],
    ["Use selective micro-influencer/UGC only where values fit", "Digital strategy", "Medium", "Medium", "Medium", "P2", "Adds social proof while avoiding generic promo noise"],
    ["Avoid flash-sale/high-frequency promo playbook as primary strategy", "Recommendation prioritization", "Medium", "Low", "High", "Do not prioritize", "May improve short-term engagement but risks premium Bali-rooted trust"],
], columns=["recommendation", "work_plan_phase", "impact", "effort", "risk_to_low_noise_positioning", "priority", "why"])

display(customer_theme_map)
display(continuous_monitoring)
display(recommendation_prioritization)
"""),
    code("""
method_notes = pd.DataFrame([
    ["Instagram", "Use manual audit, official account insights for owned accounts, or a permitted third-party export. Do not bypass login walls or collect private data.", "Store post URL, date, public metrics, caption tags, anonymized comment themes only.", "Separates observed metrics from interpretation."],
    ["TikTok", "Use public account/video audit or platform export where permitted. Avoid automated scraping that violates terms.", "Store video URL, hook, structure, visible metrics, anonymized comment themes.", "Focus on consumer questions and intent signals."],
    ["Shopee/Tokopedia", "Use public review sampling manually or allowed seller/export tools. Do not store unnecessary usernames.", "Store product, rating, review text, review date, theme tags, issue triggers.", "Compare post-purchase language against brand claims."],
    ["Official websites", "Check robots.txt before requests, rate-limit, collect only public page text and trust signals.", "Store URL, title, headings, claims, trust signals, scrape timestamp.", "Useful for positioning and SEO/discoverability benchmark."],
    ["Interpretation", "All findings should label source type and evidence strength.", "Keep raw observation and strategic implication in separate columns.", "Prevents overclaiming from small samples."],
], columns=["source_type", "ethical_collection_rule", "minimum_necessary_data", "analysis_note"])

frames = {
    "README": pd.DataFrame([
        ["Purpose", "Strategic evidence base for BHOB digital market observation, not mass scraping."],
        ["How to use", "Run this notebook in Google Colab, fill source URLs, import manual/official exports, then export/update the workbook."],
        ["Ethics", "Use public or owned data only, rate-limit, respect robots.txt, and avoid unnecessary personal identifiers."],
        ["Status", "Live platform metrics require source URLs/exports. Website observations are collected only when robots.txt allows."],
    ], columns=["item", "description"]),
    "source_registry": source_registry,
    "client_context_facts": client_context_facts,
    "competitor_benchmark": competitor_benchmark,
    "content_taxonomy": content_taxonomy,
    "trust_signal_framework": trust_signal_framework,
    "bhob_gap_assessment": bhob_gap_assessment,
    "high_performing_formats": high_performing_formats,
    "continuous_monitoring": continuous_monitoring,
    "recommendation_priority": recommendation_prioritization,
    "customer_theme_map": customer_theme_map,
    "raw_social_posts": raw_social_posts,
    "raw_comments_reviews": raw_comments_reviews,
    "website_observations": website_observations,
    "engagement_patterns": engagement_pattern_analysis,
    "comment_review_themes": comment_review_theme_frequency,
    "method_notes": method_notes,
}

with pd.ExcelWriter(EXPORT_XLSX, engine="openpyxl") as writer:
    for sheet_name, df in frames.items():
        safe_name = sheet_name[:31]
        df.to_excel(writer, sheet_name=safe_name, index=False)

print(f"Saved Excel workbook: {EXPORT_XLSX}")
"""),
    md("""
## Optional Google Sheets Upload

Run this section only in Google Colab if you want to create a Google Sheets version. It will ask for your Google authorization.
"""),
    code("""
def upload_frames_to_google_sheets(frames, spreadsheet_title="BHOB Digital Market Observation Spreadsheet"):
    from google.colab import auth
    import gspread
    from google.auth import default

    auth.authenticate_user()
    creds, _ = default()
    gc = gspread.authorize(creds)
    sh = gc.create(spreadsheet_title)

    first = True
    for sheet_name, df in frames.items():
        safe_name = sheet_name[:99]
        worksheet = sh.sheet1 if first else sh.add_worksheet(title=safe_name, rows=max(len(df) + 5, 50), cols=max(len(df.columns) + 5, 10))
        if first:
            worksheet.update_title(safe_name)
            first = False
        values = [df.columns.tolist()] + df.fillna("").astype(str).values.tolist()
        worksheet.update(values)
    return sh.url


# Uncomment to upload after reviewing the frames.
# sheet_url = upload_frames_to_google_sheets(frames)
# print(sheet_url)
"""),
    md("""
## Strategic Interpretation Guide

Use the exported workbook to support the work plan phases:

- Marketplace/customer assessment: comment and review themes, review-vs-brand-claim gap, purchase-intent questions.
- STP analysis: audience needs by platform, expatriate versus local Indonesian trust triggers, sensitive-skin and wellness segments.
- Digital marketing strategy crafting: content pillars, account role clarity, low-noise cadence, proof-point translation.
- Recommendation prioritization: prioritize high-trust, low-noise actions before paid ads or high-frequency promotion.

Default strategic answer if evidence supports the current hypothesis: BHOB should grow digital discoverability through calm, proof-led education and clearer purchase paths, not through noisy promotion. The strongest proof points to digitize are BPOM CPOTB/CPKB, halal, certified SKUs, farmer partnerships, 70+ premium retail outlets, and institutional recognition.
"""),
]


def write_notebook():
    nb = {
        "cells": NOTEBOOK_CELLS,
        "metadata": {
            "colab": {"provenance": []},
            "kernelspec": {"display_name": "Python 3", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NOTEBOOK_PATH.write_text(json.dumps(nb, indent=2), encoding="utf-8")


def write_workbook():
    frames = starter_frames()
    frames["raw_social_posts"].to_csv(SOCIAL_TEMPLATE_PATH, index=False)
    frames["raw_comments_reviews"].to_csv(COMMENTS_TEMPLATE_PATH, index=False)

    with pd.ExcelWriter(WORKBOOK_PATH, engine="openpyxl") as writer:
        for sheet_name, df in frames.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)

    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    wb = load_workbook(WORKBOOK_PATH)
    header_fill = PatternFill("solid", fgColor="B7D1C3")
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = header_fill
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        for col_idx, column_cells in enumerate(ws.columns, start=1):
            max_length = 0
            for cell in column_cells:
                value = "" if cell.value is None else str(cell.value)
                max_length = max(max_length, min(len(value), 60))
                cell.alignment = Alignment(wrap_text=True, vertical="top")
            ws.column_dimensions[get_column_letter(col_idx)].width = max(12, min(max_length + 2, 48))
    wb.save(WORKBOOK_PATH)


if __name__ == "__main__":
    write_notebook()
    write_workbook()
    print(f"Created {NOTEBOOK_PATH}")
    print(f"Created {WORKBOOK_PATH}")
    print(f"Created {SOCIAL_TEMPLATE_PATH}")
    print(f"Created {COMMENTS_TEMPLATE_PATH}")
