import nbformat as nbf
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_PATH = ROOT / "02_code/notebooks/BHOB_Marketplace_Customer_Needs_Wants_Mapping_Analysis.ipynb"


analysis_code = r'''
from pathlib import Path
from collections import Counter
from matplotlib.patches import Patch
import json
import math
import re
import textwrap

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


ROOT = Path.cwd()
for candidate in [ROOT, *ROOT.parents]:
    if (candidate / "01_outputs/final_datasets").exists():
        ROOT = candidate
        break

SOCIAL_PATH = ROOT / "01_outputs/final_datasets/BHOB_raw_social_posts_template.csv"
COMMENTS_PATH = ROOT / "01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv"
FIG_DIR = ROOT / "01_outputs/reports/figures/marketplace_needs_wants"
LATEX_DIR = ROOT / "01_outputs/reports/Final Reports"
METHODOLOGY_PATH = ROOT / "99_archive/report_notes/BHOB_Marketplace_Customer_Needs_Wants_Methodology.md"
TEX_PATH = LATEX_DIR / "BHOB_Marketplace_Customer_Needs_Wants_Mapping.tex"
NEEDS_MATRIX_PATH = ROOT / "01_outputs/final_datasets/BHOB_needs_wants_theme_matrix.csv"
PLATFORM_ROLE_PATH = ROOT / "01_outputs/final_datasets/BHOB_platform_role_matrix.csv"
GAP_MATRIX_PATH = ROOT / "01_outputs/final_datasets/BHOB_marketplace_gap_matrix.csv"
CONTENT_REACTION_PATH = ROOT / "01_outputs/final_datasets/BHOB_content_reaction_summary.csv"

FIG_DIR.mkdir(parents=True, exist_ok=True)
LATEX_DIR.mkdir(parents=True, exist_ok=True)
METHODOLOGY_PATH.parent.mkdir(parents=True, exist_ok=True)
for old_figure in FIG_DIR.glob("*.png"):
    old_figure.unlink()

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 240,
    "font.family": "DejaVu Sans",
    "axes.titlesize": 13,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
})


LABEL_MAP = {
    "shipping_packaging": "Shipping & Packaging",
    "sensory_language": "Sensory Language",
    "safety_skin_sensitivity": "Safety / Skin Sensitivity",
    "repeat_purchase": "Repeat Purchase",
    "price_value": "Price / Value",
    "original_product_trust": "Original Product Trust",
    "ingredient_trust": "Ingredient Trust",
    "general_reaction": "General Reaction",
    "purchase_or_info_request": "Purchase / Information Request",
    "trust_safety_or_suitability_question": "Trust / Safety / Suitability Question",
    "effectiveness": "Effectiveness",
    "emotional_language": "Emotional Language",
    "authenticity_perception": "Authenticity Perception",
    "seller_responsiveness": "Seller Responsiveness",
    "first_trial_uncertainty": "First-Trial Uncertainty",
    "first_trial": "First Trial",
    "general_marketplace_feedback": "General Marketplace Feedback",
    "neutral_delivery_confirmation": "Neutral Delivery Confirmation",
    "expiry_date_trust": "Expiry-Date Trust",
    "expiry_trust": "Expiry Trust",
    "scent": "Scent",
    "post_purchase_satisfaction": "Post-Purchase Satisfaction",
    "social_proof_language": "Social-Proof Language",
    "skin_type_specificity": "Skin-Type Specificity",
    "sustainability_signal": "Sustainability Signal",
    "sustainability_or_low_waste_packaging": "Sustainability / Low-Waste Packaging",
    "skepticism_patterns": "Skepticism Patterns",
    "loyalty_reorder": "Loyalty / Reorder",
    "trust_reassurance": "Trust Reassurance",
    "marketplace_social_proof": "Marketplace Social Proof",
    "complaint_late_delivery": "Late Delivery Complaint",
    "complaint_damage": "Damage / Leakage Complaint",
    "complaint_mismatch": "Mismatch Complaint",
    "complaint_price": "Price Complaint",
    "product_not_suitable_or_irritation": "Product Not Suitable / Irritation",
    "packaging_or_delivery_damage": "Packaging / Delivery Damage",
    "shipping_delay": "Shipping Delay",
    "price_concern": "Price Concern",
    "general_dissatisfaction": "General Dissatisfaction",
    "seller_service_issue": "Seller Service Issue",
    "short_expiry_concern": "Short Expiry Concern",
    "size_expectation_issue": "Size Expectation Issue",
    "limited_scent_longevity": "Limited Scent Longevity",
    "marketplace_review": "Marketplace Review",
    "social_comment": "Social Comment",
    "social_post": "Social Post",
    "marketplace_metadata": "Marketplace Metadata",
    "collection_target": "Collection Target",
    "positive_uncertain": "Positive (Uncertain)",
    "positive": "Positive",
    "neutral": "Neutral",
    "mixed": "Mixed",
    "negative": "Negative",
    "not_visible": "Not Visible",
    "not_collected": "Not Collected",
    "visible_accessibility_alt": "Visible Accessibility Alt",
    "not_applicable": "Not Applicable",
    "instagram": "Instagram",
    "tiktok": "TikTok",
    "tokopedia": "Tokopedia",
    "shopee": "Shopee",
    "marketplace": "Marketplace",
    "bhob": "BHOB",
    "sensatia_botanicals": "Sensatia Botanicals",
    "utama_spice": "Utama Spice",
    "the_body_shop_indonesia": "The Body Shop Indonesia",
    "general_wellness": "General Wellness",
    "skin_body_care": "Skin / Body Care",
    "promotion_or_conversion": "Promotion / Conversion",
    "ingredient_benefit": "Ingredient Benefit",
    "sustainability_story": "Sustainability Story",
    "event_or_partnership": "Event / Partnership",
    "health_need_education": "Health-Need Education",
    "brand_awareness": "Brand Awareness",
    "commerce": "Commerce",
    "personal_care_education": "Personal-Care Education",
    "ingredient_or_safety_trust": "Ingredient / Safety Trust",
    "usage_education": "Usage Education",
    "sustainability": "Sustainability",
    "ingredient_education": "Ingredient Education",
    "wellness_education": "Wellness Education",
    "brand_activity": "Brand Activity",
    "institutional_credibility": "Institutional Credibility",
    "education": "Education",
    "awareness": "Awareness",
    "conversion": "Conversion",
    "trust_building": "Trust-Building",
    "none_visible": "None Visible",
    "commercial_offer": "Commercial Offer",
    "use_or_product_knowledge": "Use / Product Knowledge",
    "ingredient_certification_or_safety_cue": "Ingredient / Certification / Safety Cue",
    "use_demonstration": "Use Demonstration",
    "sustainability_cue": "Sustainability Cue",
    "ingredient_transparency": "Ingredient Transparency",
    "wellness_education": "Wellness Education",
    "activity_or_presence_cue": "Activity / Presence Cue",
    "institutional_or_partnership_proof": "Institutional / Partnership Proof",
    "short_video": "Short Video",
    "reel": "Reel",
    "image_or_carousel": "Image / Carousel",
    "none": "None",
    "uncoded": "Uncoded",
}


def safe_name(value):
    return re.sub(r"[^a-z0-9]+", "_", str(value).lower()).strip("_")


def split_multi(value):
    text = str(value or "").strip()
    if not text:
        return []
    return [p.strip() for p in re.split(r"\s*;\s*", text) if p.strip()]


def pretty_label(value):
    text = str(value if value is not None else "").strip()
    if not text:
        return "Uncoded"
    parts = split_multi(text)
    if len(parts) > 1:
        return "; ".join(pretty_label(p) for p in parts)
    key = safe_name(text)
    if key in LABEL_MAP:
        return LABEL_MAP[key]
    cleaned = re.sub(r"[_]+", " ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:1].upper() + cleaned[1:] if cleaned else "Uncoded"


def pretty_list(values, limit=None):
    values = list(values or [])
    if limit is not None:
        values = values[:limit]
    return "; ".join(pretty_label(v) for v in values) if values else "Uncoded"


def wrap_chart_label(value, width=34):
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    return "\n".join(textwrap.wrap(text, width=width, break_long_words=False)) if text else "Uncoded"


def latex_escape(value):
    text = str(value if value is not None else "")
    text = text.encode("ascii", "ignore").decode("ascii")
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_\allowbreak ",
        "/": r"/\allowbreak ",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def is_unavailable(value):
    return str(value or "").strip().lower() in {"", "not visible", "not_visible", "not collected", "not_collected", "n/a", "na"}


def parse_metric(value):
    text = str(value or "").strip().replace(",", "")
    if is_unavailable(text):
        return np.nan
    m = re.match(r"^([0-9]+(?:\.[0-9]+)?)([kKmM]?)$", text)
    if not m:
        return np.nan
    num = float(m.group(1))
    suffix = m.group(2).lower()
    if suffix == "k":
        num *= 1000
    elif suffix == "m":
        num *= 1000000
    return num


def norm_sentiment(raw, text="", themes="", complaint=""):
    s = str(raw or "").strip().lower()
    if s in {"positive", "positive_summary"}:
        return "positive"
    if s == "positive_uncertain":
        return "positive_uncertain"
    if s in {"neutral", "mixed", "negative"}:
        return s
    combined = f"{text} {themes} {complaint}".lower()
    if any(w in combined for w in ["rusak", "bocor", "kecewa", "mahal", "lama", "telat", "tidak sesuai", "complaint"]):
        return "mixed"
    if any(w in combined for w in ["bagus", "mantap", "suka", "puas", "recommended", "cepat", "aman", "cocok", "love"]):
        return "positive"
    return "neutral"


sentiment_score_map = {
    "negative": -1.0,
    "mixed": -0.35,
    "neutral": 0.0,
    "positive_uncertain": 0.55,
    "positive": 1.0,
}


def display_series(series):
    out = series.copy()
    out.index = [pretty_label(i) for i in out.index]
    return out


def display_table(df):
    out = df.copy()
    out.index = [pretty_label(i) for i in out.index]
    out.columns = [pretty_label(c) for c in out.columns]
    return out


def savefig(filename):
    path = FIG_DIR / filename
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    return path


def plot_bar(series, title, xlabel, ylabel, filename, color="#4C78A8", horizontal=True, value_fmt="int"):
    series = display_series(series.dropna())
    if series.empty:
        return None
    fig_h = max(4.5, min(11.5, 0.38 * len(series) + 2.0))
    plt.figure(figsize=(9.5, fig_h))
    if horizontal:
        ordered = series.sort_values()
        y_pos = np.arange(len(ordered))
        plt.barh(y_pos, ordered.values, color=color)
        plt.yticks(y_pos, [wrap_chart_label(v, 36) for v in ordered.index.astype(str)])
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        max_value = max(ordered.values) if len(ordered.values) else 0
        if max_value > 0:
            plt.xlim(0, max_value * 1.12)
        for i, v in enumerate(ordered.values):
            label = f" {v:,.0f}" if value_fmt == "int" else f" {v:,.1f}"
            plt.text(v, i, label, va="center", fontsize=8)
    else:
        plt.bar(series.index.astype(str), series.values, color=color)
        plt.ylabel(xlabel)
        plt.xlabel(ylabel)
        plt.xticks(rotation=35, ha="right")
        for i, v in enumerate(series.values):
            label = f"{v:,.0f}" if value_fmt == "int" else f"{v:,.1f}"
            plt.text(i, v, label, ha="center", va="bottom", fontsize=8)
    plt.title(title)
    return savefig(filename)


def plot_stacked_counts(table, title, ylabel, filename, normalize_rows=False):
    if table.empty:
        return None
    data = display_table(table)
    if normalize_rows:
        data = data.div(data.sum(axis=1), axis=0).fillna(0) * 100
    ax = data.plot(kind="bar", stacked=True, figsize=(10.5, 6), colormap="tab20")
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    ax.legend(title="", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.xticks(rotation=30, ha="right")
    return savefig(filename)


def plot_heatmap(df, title, filename, cmap="YlGnBu", fmt=".0f", figsize=None, annot=True):
    if df.empty:
        return None
    data = display_table(df)
    if figsize is None:
        figsize = (max(7.5, 0.75 * len(data.columns) + 3), max(4.8, 0.45 * len(data.index) + 2.2))
    plt.figure(figsize=figsize)
    sns.heatmap(data, cmap=cmap, annot=annot, fmt=fmt, linewidths=0.35, linecolor="white", cbar_kws={"shrink": 0.8})
    plt.title(title)
    plt.xlabel("")
    plt.ylabel("")
    return savefig(filename)


def truncate(value, n=80):
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    text = re.sub(r"@[A-Za-z0-9_][A-Za-z0-9_.-]*", "[creator mention]", text)
    return text if len(text) <= n else text[: n - 3] + "..."


def table_figure(df, title, filename, max_rows=12, font_size=7.5, row_height=0.45):
    view = df.head(max_rows).copy()
    for col in view.columns:
        view[col] = view[col].map(lambda x: truncate(x, 90))
    fig_h = max(3.5, row_height * (len(view) + 1.8))
    fig, ax = plt.subplots(figsize=(14, fig_h))
    ax.axis("off")
    table = ax.table(cellText=view.values, colLabels=view.columns, loc="center", cellLoc="left")
    table.auto_set_font_size(False)
    table.set_fontsize(font_size)
    table.scale(1, 1.35)
    for (r, c), cell in table.get_celld().items():
        if r == 0:
            cell.set_text_props(weight="bold", color="white")
            cell.set_facecolor("#2F4B7C")
        else:
            cell.set_facecolor("#F7F7F7" if r % 2 else "white")
    plt.title(title, pad=14)
    return savefig(filename)


def split_row_signals(row):
    parts = []
    for col in ["themes", "primary_theme", "secondary_theme", "trust_signal", "purchase_signal", "emotional_signal", "complaint_type", "purchase_stage"]:
        if col in row.index:
            parts.extend(split_multi(row.get(col, "")))
    return [p for p in parts if p]


def row_text_blob(row, include_text=True):
    fields = ["themes", "primary_theme", "secondary_theme", "trust_signal", "purchase_signal", "emotional_signal", "complaint_type", "purchase_stage", "content_category", "content_pillars", "strategic_purpose", "trust_signal_used", "cta_type", "post_type", "visual_style", "key_message", "audience_reaction_notes", "observed_fact_notes", "interpretation_notes"]
    if include_text:
        fields.extend(["text", "caption", "product_or_post"])
    return " ".join(str(row.get(f, "")) for f in fields).lower()


def any_term(blob, terms):
    return any(term.lower() in blob for term in terms)


def confidence_from_count(count, sources=1):
    if count >= 150 or (count >= 80 and sources >= 2):
        return "High"
    if count >= 30:
        return "Medium"
    return "Low"


def latex_table_from_df(df, columns=None, max_rows=None, font="auto", widths=None, landscape=False, arraystretch=1.12):
    if columns is not None:
        df = df[columns]
    if max_rows is not None:
        df = df.head(max_rows)
    df = df.copy()
    n_cols = max(1, df.shape[1])
    if widths is None:
        if n_cols == 1:
            widths = [0.94]
        else:
            table_width = 0.92 if n_cols >= 6 else 0.96
            first_width = 0.22 if n_cols >= 5 else 0.34
            remaining = (table_width - first_width) / (n_cols - 1)
            widths = [first_width] + [remaining] * (n_cols - 1)
    if len(widths) != n_cols:
        raise ValueError(f"Expected {n_cols} column widths, received {len(widths)}")
    col_spec = "".join(f">{{\\raggedright\\arraybackslash}}p{{{w:.3f}\\linewidth}}" for w in widths)
    if font == "auto":
        size = r"\footnotesize" if n_cols >= 5 else r"\small"
    else:
        size = font
    lines = []
    if landscape:
        lines.append(r"\begin{landscape}")
    lines.extend([r"\begingroup", size, rf"\renewcommand{{\arraystretch}}{{{arraystretch}}}", r"\setlength{\tabcolsep}{2pt}", r"\setlength{\LTleft}{0pt}", r"\setlength{\LTright}{0pt}", r"\begin{longtable}{" + col_spec + "}", r"\toprule"])
    lines.append(" & ".join(latex_escape(c) for c in df.columns) + r" \\")
    lines.append(r"\midrule")
    lines.append(r"\endfirsthead")
    lines.append(r"\toprule")
    lines.append(" & ".join(latex_escape(c) for c in df.columns) + r" \\")
    lines.append(r"\midrule")
    lines.append(r"\endhead")
    for _, row in df.iterrows():
        lines.append(" & ".join(latex_escape(row[c]) for c in df.columns) + r" \\")
    lines.append(r"\bottomrule")
    lines.append(r"\end{longtable}")
    lines.append(r"\endgroup")
    if landscape:
        lines.append(r"\end{landscape}")
    return "\n".join(lines)


# Load canonical datasets.
social = pd.read_csv(SOCIAL_PATH, keep_default_na=False)
comments = pd.read_csv(COMMENTS_PATH, keep_default_na=False)

social_real = social[social["record_type"].eq("social_post")].copy()
social_targets = social[social["record_type"].eq("collection_target")].copy()
customer = comments[comments["record_type"].isin(["marketplace_review", "social_comment"])].copy()
marketplace = comments[comments["record_type"].eq("marketplace_review")].copy()
social_comments = comments[comments["record_type"].eq("social_comment")].copy()
metadata = comments[comments["record_type"].eq("marketplace_metadata")].copy()
comment_targets = comments[comments["record_type"].eq("collection_target")].copy()

customer["sentiment_norm"] = customer.apply(lambda r: norm_sentiment(r.get("sentiment"), r.get("text"), r.get("themes"), r.get("complaint_type")), axis=1)
marketplace["sentiment_norm"] = marketplace.apply(lambda r: norm_sentiment(r.get("sentiment"), r.get("text"), r.get("themes"), r.get("complaint_type")), axis=1)
social_comments["sentiment_norm"] = social_comments.apply(lambda r: norm_sentiment(r.get("sentiment"), r.get("text"), r.get("themes"), r.get("complaint_type")), axis=1)
customer["sentiment_score"] = customer["sentiment_norm"].map(sentiment_score_map).fillna(0.0)
marketplace["sentiment_score"] = marketplace["sentiment_norm"].map(sentiment_score_map).fillna(0.0)

for df in [customer, marketplace, social_comments]:
    df["theme_list"] = df["themes"].apply(split_multi)
    df["trust_list"] = df["trust_signal"].apply(split_multi)
    df["purchase_list"] = df["purchase_signal"].apply(split_multi)
    df["complaint_clean"] = df["complaint_type"].replace("", "none")

for col in ["views", "likes", "comments", "shares", "saves"]:
    social_real[f"{col}_num"] = social_real[col].map(parse_metric)

all_real = pd.concat([
    social_real.assign(evidence_type="social_post", text_for_analysis=social_real["caption"].fillna("")),
    customer.assign(evidence_type=customer["record_type"], text_for_analysis=customer["text"].fillna("")),
], ignore_index=True, sort=False)

figures = {}


# Evidence audit charts.
evidence_composition = pd.concat([
    social.assign(dataset="social_posts"),
    comments.assign(dataset="comments_reviews"),
], ignore_index=True, sort=False)
record_type_counts = evidence_composition["record_type"].value_counts()
platform_counts = evidence_composition["platform"].value_counts()
brand_counts = evidence_composition["brand"].value_counts()
composition_table = pd.crosstab(evidence_composition["platform"], evidence_composition["record_type"])
figures["evidence_composition_platform_record_type"] = plot_stacked_counts(composition_table, "Evidence Composition by Platform and Record Type", "Rows", "evidence_composition_platform_record_type.png")
platform_brand_real = pd.crosstab(all_real["brand"], all_real["platform"])
figures["platform_brand_evidence_heatmap"] = plot_heatmap(platform_brand_real, "Real Evidence Rows by Platform and Brand", "platform_brand_evidence_heatmap.png")

metric_availability_rows = []
for metric in ["views", "likes", "comments", "shares", "saves"]:
    valid = int(social_real[f"{metric}_num"].notna().sum())
    metric_availability_rows.append({"Metric": metric.title(), "Valid rows": valid, "Unavailable rows": int(len(social_real) - valid), "Availability %": round(valid / max(1, len(social_real)) * 100, 1)})
metric_availability_df = pd.DataFrame(metric_availability_rows)


# Marketplace dynamics.
market_review_volume = pd.crosstab(marketplace["brand"], marketplace["platform"])
figures["marketplace_review_volume_brand_platform"] = plot_stacked_counts(market_review_volume, "Marketplace Review Volume by Brand and Platform", "Review rows", "marketplace_review_volume_brand_platform.png")

market_sentiment_index = marketplace.assign(brand_platform=marketplace["brand"] + " / " + marketplace["platform"])
market_sentiment = pd.crosstab(market_sentiment_index["brand_platform"], market_sentiment_index["sentiment_norm"]).reindex(columns=["positive", "positive_uncertain", "neutral", "mixed", "negative"], fill_value=0)
figures["marketplace_sentiment_brand_platform"] = plot_stacked_counts(market_sentiment, "Marketplace Sentiment by Brand and Platform", "Review rows", "marketplace_sentiment_brand_platform.png")

market_theme_counter = Counter(t for themes in marketplace["theme_list"] for t in themes)
market_top_themes = pd.Series(dict(market_theme_counter.most_common(18)))
figures["top_marketplace_review_themes"] = plot_bar(market_top_themes.head(15), "Top Marketplace Review Themes", "Rows containing theme", "Theme", "top_marketplace_review_themes.png", color="#F28E2B")

market_theme_rows = []
for _, row in marketplace.iterrows():
    for theme in row["theme_list"]:
        market_theme_rows.append({"platform": row["platform"], "brand": row["brand"], "theme": theme})
market_theme_df = pd.DataFrame(market_theme_rows)
market_top_theme_names = list(market_top_themes.head(14).index)
figures["marketplace_theme_by_platform_heatmap"] = plot_heatmap(pd.crosstab(market_theme_df["theme"], market_theme_df["platform"]).reindex(market_top_theme_names).fillna(0), "Marketplace Themes by Platform", "marketplace_theme_by_platform_heatmap.png", figsize=(7.5, 8))
figures["marketplace_theme_by_brand_heatmap"] = plot_heatmap(pd.crosstab(market_theme_df["theme"], market_theme_df["brand"]).reindex(market_top_theme_names).fillna(0), "Marketplace Themes by Brand", "marketplace_theme_by_brand_heatmap.png", figsize=(9.5, 8))

market_complaints = marketplace.loc[marketplace["complaint_clean"].ne("none"), "complaint_clean"].value_counts()
figures["marketplace_complaint_type_frequency"] = plot_bar(market_complaints.head(15), "Marketplace Complaint Types", "Review rows", "Complaint type", "marketplace_complaint_type_frequency.png", color="#E15759")
market_trust_counter = Counter(t for values in marketplace["trust_list"] for t in values)
figures["marketplace_trust_signal_frequency"] = plot_bar(pd.Series(dict(market_trust_counter.most_common(15))), "Marketplace Trust Signal Frequency", "Review rows", "Trust signal", "marketplace_trust_signal_frequency.png", color="#76B7B2")
market_purchase_counter = Counter(t for values in marketplace["purchase_list"] for t in values)
figures["marketplace_purchase_signal_frequency"] = plot_bar(pd.Series(dict(market_purchase_counter.most_common(15))), "Marketplace Purchase Signal Frequency", "Review rows", "Purchase signal", "marketplace_purchase_signal_frequency.png", color="#B07AA1")


def parse_metadata_row(row):
    text = str(row.get("text", ""))
    out = {"brand": row.get("brand"), "platform": row.get("platform"), "metadata_type": row.get("product_or_post"), "rating": row.get("rating")}
    ratings = re.search(r"([0-9]+(?:\.[0-9]+)?k?|[0-9]+)\s+ratings", text, re.I)
    reviews = re.search(r"([0-9]+(?:\.[0-9]+)?k?|[0-9]+)\s+reviews", text, re.I)
    sold = re.search(r"and\s+([0-9]+(?:\.[0-9]+)?k?|[0-9]+)\s+sold", text, re.I)
    rating_count = re.search(r"rating\s+[0-9.]+\s+\(([0-9]+(?:\.[0-9]+)?k?|[0-9]+)\s*shown?\)", text, re.I)
    satisfaction = re.search(r"([0-9]+)%\s+buyer satisfaction", text, re.I)
    out["ratings_count"] = parse_metric(ratings.group(1)) if ratings else (parse_metric(rating_count.group(1)) if rating_count else np.nan)
    out["reviews_count"] = parse_metric(reviews.group(1)) if reviews else np.nan
    out["sold_count"] = parse_metric(sold.group(1)) if sold else np.nan
    out["buyer_satisfaction_pct"] = float(satisfaction.group(1)) if satisfaction else np.nan
    return out


metadata_summary_df = pd.DataFrame([parse_metadata_row(row) for _, row in metadata.iterrows()]) if not metadata.empty else pd.DataFrame()
if not metadata_summary_df.empty:
    review_meta = metadata_summary_df.groupby("brand")["reviews_count"].max().dropna().sort_values(ascending=False)
    sold_meta = metadata_summary_df.groupby("brand")["sold_count"].max().dropna().sort_values(ascending=False)
    figures["tokopedia_metadata_review_volume"] = plot_bar(review_meta, "Tokopedia Metadata: Visible Review Counts", "Review-count metadata", "Brand", "tokopedia_metadata_review_volume.png", color="#4E79A7")
    figures["tokopedia_metadata_sold_volume"] = plot_bar(sold_meta, "Tokopedia Metadata: Visible Sold Volume", "Sold-count metadata", "Brand", "tokopedia_metadata_sold_volume.png", color="#59A14F")


# Social content and reaction analysis.
social_count_table = pd.crosstab(social_real["brand"], social_real["platform"])
figures["social_post_count_platform_brand"] = plot_stacked_counts(social_count_table, "Social Post Count by Brand and Platform", "Post rows", "social_post_count_platform_brand.png")
content_category_counts = social_real["content_category"].value_counts()
figures["social_content_category_distribution"] = plot_bar(content_category_counts, "Social Post Content Category Distribution", "Post rows", "Content category", "social_content_category_distribution.png", color="#EDC948")
figures["social_content_category_by_brand_heatmap"] = plot_heatmap(pd.crosstab(social_real["content_category"], social_real["brand"]), "Social Content Category by Brand", "social_content_category_by_brand_heatmap.png", figsize=(9.5, 7))
figures["social_strategic_purpose_by_brand"] = plot_heatmap(pd.crosstab(social_real["strategic_purpose"], social_real["brand"]), "Social Strategic Purpose by Brand", "social_strategic_purpose_by_brand.png", figsize=(9.5, 5.5))
figures["social_trust_signal_used_by_brand"] = plot_heatmap(pd.crosstab(social_real["trust_signal_used"], social_real["brand"]), "Social Trust Signals Used by Brand", "social_trust_signal_used_by_brand.png", figsize=(10.5, 7))

tiktok_posts = social_real[social_real["platform"].eq("TikTok")].copy()
tiktok_posts["views_num"] = tiktok_posts["views"].map(parse_metric)
tiktok_view_valid = tiktok_posts[tiktok_posts["views_num"].notna()].copy()
tiktok_view_analysis_possible = not tiktok_view_valid.empty
if tiktok_view_analysis_possible:
    plt.figure(figsize=(9, 5.5))
    sns.histplot(tiktok_view_valid["views_num"], bins=30, color="#4C78A8")
    plt.title("TikTok Views Distribution (Available Metrics Only)")
    plt.xlabel("Views")
    plt.ylabel("Posts")
    figures["tiktok_views_distribution"] = savefig("tiktok_views_distribution.png")

    top_tiktok = tiktok_view_valid.sort_values("views_num", ascending=False).head(12).copy()
    top_tiktok["plot_label"] = top_tiktok.apply(lambda r: f"{r['brand']} | {truncate(r.get('key_message') or r.get('caption'), 55)}", axis=1)
    figures["top_tiktok_posts_by_views"] = plot_bar(top_tiktok.set_index("plot_label")["views_num"].sort_values(ascending=False), "Top TikTok Posts by Visible Views", "Views", "Post", "top_tiktok_posts_by_views.png", color="#9C755F")
    figures["tiktok_views_by_content_category"] = plot_bar(tiktok_view_valid.groupby("content_category")["views_num"].median().sort_values(ascending=False), "Median TikTok Views by Content Category", "Median views", "Content category", "tiktok_views_by_content_category.png", color="#EDC948")
    figures["tiktok_views_by_brand"] = plot_bar(tiktok_view_valid.groupby("brand")["views_num"].median().sort_values(ascending=False), "Median TikTok Views by Brand", "Median views", "Brand", "tiktok_views_by_brand.png", color="#59A14F")
    figures["tiktok_views_by_strategic_purpose"] = plot_bar(tiktok_view_valid.groupby("strategic_purpose")["views_num"].median().sort_values(ascending=False), "Median TikTok Views by Strategic Purpose", "Median views", "Strategic purpose", "tiktok_views_by_strategic_purpose.png", color="#76B7B2")
    figures["tiktok_views_by_post_type"] = plot_bar(tiktok_view_valid.groupby("post_type")["views_num"].median().sort_values(ascending=False), "Median TikTok Views by Post Type", "Median views", "Post type", "tiktok_views_by_post_type.png", color="#B07AA1")

comment_theme_counter = Counter(t for themes in social_comments["theme_list"] for t in themes)
figures["social_comment_theme_distribution"] = plot_bar(pd.Series(dict(comment_theme_counter.most_common(15))), "Social Comment Theme Distribution", "Comment rows", "Theme", "social_comment_theme_distribution.png", color="#4E79A7")
comment_theme_rows = []
for _, row in social_comments.iterrows():
    for theme in row["theme_list"]:
        comment_theme_rows.append({"platform": row["platform"], "brand": row["brand"], "theme": theme})
comment_theme_df = pd.DataFrame(comment_theme_rows)
if not comment_theme_df.empty:
    figures["social_comment_theme_by_platform"] = plot_heatmap(pd.crosstab(comment_theme_df["theme"], comment_theme_df["platform"]), "Social Comment Themes by Platform", "social_comment_theme_by_platform.png", figsize=(7.8, 5.8))

comments_by_post = social_comments.groupby("source_post_url").size().rename("captured_visible_comment_rows")
social_post_reactions = social_real.merge(comments_by_post, left_on="post_url", right_index=True, how="left")
social_post_reactions["captured_visible_comment_rows"] = social_post_reactions["captured_visible_comment_rows"].fillna(0).astype(int)
joined_comments = social_comments.merge(social_real[["post_url", "content_category", "strategic_purpose", "post_type"]], left_on="source_post_url", right_on="post_url", how="left")
comment_patterns = joined_comments.groupby(["platform", "brand", "content_category", "strategic_purpose"])["primary_theme"].apply(lambda s: pretty_list(Counter(s).most_common(3)[i][0] for i in range(min(3, len(Counter(s)))))).rename("visible_customer_reaction_pattern").reset_index()
if not joined_comments.empty:
    figures["captured_comments_by_content_category"] = plot_bar(joined_comments["content_category"].fillna("uncoded").value_counts().head(12), "Captured Social Comments by Content Category", "Captured comment rows", "Content category", "captured_comments_by_content_category.png", color="#4E79A7")
content_reaction_summary = social_post_reactions.groupby(["platform", "brand", "content_category", "strategic_purpose", "post_type"], dropna=False).agg(
    post_rows=("record_type", "size"),
    view_available_rows=("views_num", lambda s: int(s.notna().sum())),
    avg_views=("views_num", "mean"),
    median_views=("views_num", "median"),
    max_views=("views_num", "max"),
    captured_visible_comment_rows=("captured_visible_comment_rows", "sum"),
).reset_index()
content_reaction_summary = content_reaction_summary.merge(comment_patterns, on=["platform", "brand", "content_category", "strategic_purpose"], how="left")
content_reaction_summary["visible_customer_reaction_pattern"] = content_reaction_summary["visible_customer_reaction_pattern"].fillna("No captured comments tied to this content group")
content_reaction_summary["interpretation"] = np.where(content_reaction_summary["view_available_rows"].gt(0), "TikTok visibility can be compared cautiously using views", "Analyze as content supply/comment evidence; engagement metrics unavailable")
content_reaction_summary.to_csv(CONTENT_REACTION_PATH, index=False)

content_reaction_category_df = social_post_reactions.groupby("content_category", dropna=False).agg(
    post_rows=("record_type", "size"),
    view_available_rows=("views_num", lambda s: int(s.notna().sum())),
    median_views=("views_num", "median"),
    captured_visible_comment_rows=("captured_visible_comment_rows", "sum"),
).reset_index()
content_reaction_category_df = content_reaction_category_df.sort_values(["view_available_rows", "median_views", "captured_visible_comment_rows"], ascending=[False, False, False])
content_reaction_report_df = content_reaction_category_df.head(10).copy()
content_reaction_report_df["content_category"] = content_reaction_report_df["content_category"].map(pretty_label)
content_reaction_report_df["median_views"] = content_reaction_report_df["median_views"].map(lambda x: "Not available" if pd.isna(x) else f"{x:,.0f}")
content_reaction_report_df["evidence_use"] = np.where(content_reaction_report_df["view_available_rows"].gt(0), "TikTok visibility and captured comments", "Content supply and captured comments only")
content_reaction_report_df.columns = ["Content category", "Posts", "Rows with TikTok views", "Median TikTok views", "Captured comments", "Evidence use"]


# Needs/wants and barriers.
need_definitions = [
    {"need_want": "Reliable shipping and packaging", "description": "Customers need confidence that products arrive safely, intact, and without leakage.", "signals": ["shipping_packaging", "safe packaging", "packing", "damage", "bocor", "leak", "late_delivery", "delivery"], "related_trust_signal": "Safe packaging / delivery", "related_purchase_barrier": "Shipping and packaging risk", "related_content_format": "Marketplace proof block; review highlights; shipping reassurance"},
    {"need_want": "Safe / gentle / sensitive-skin fit", "description": "Customers need confidence that products suit their skin/body context and will not irritate.", "signals": ["safety_skin_sensitivity", "skin safety", "suitability", "cocok", "aman", "sensitif", "sensitive", "jerawat", "irritation"], "related_trust_signal": "Safety / suitability proof", "related_purchase_barrier": "Product suitability uncertainty", "related_content_format": "Suitability matrix; FAQ; ingredient-role explainer"},
    {"need_want": "Product effectiveness", "description": "Customers want evidence that the product works for the stated use case.", "signals": ["effectiveness", "hasil", "efektif", "works", "manjur", "clearing", "anti dandruff"], "related_trust_signal": "Review proof and usage evidence", "related_purchase_barrier": "Unclear product benefit", "related_content_format": "Routine demo; before/after stated cautiously; review theme summary"},
    {"need_want": "Original / authentic product assurance", "description": "Customers need reassurance that marketplace products are original and official.", "signals": ["original_product_trust", "authenticity", "ori", "original", "official", "authentic"], "related_trust_signal": "Original-product proof", "related_purchase_barrier": "Fake product concern", "related_content_format": "Official-store cue; authenticity note; PDP proof block"},
    {"need_want": "Pleasant scent and texture", "description": "Customers want sensory reassurance about scent, texture, softness, and product feel.", "signals": ["sensory_language", "scent", "wangi", "aroma", "tekstur", "texture", "lembut"], "related_trust_signal": "Sensory review language", "related_purchase_barrier": "Scent/texture mismatch", "related_content_format": "Texture/scent explainer; ritual demo; sensory review highlight"},
    {"need_want": "Ingredient transparency and natural/herbal credibility", "description": "Customers need natural/herbal claims to be specific and credible.", "signals": ["ingredient_trust", "ingredient", "natural", "herbal", "botanical", "sustainability", "ingredient_benefit", "ingredient_transparency"], "related_trust_signal": "Ingredient and sourcing proof", "related_purchase_barrier": "Skepticism toward vague natural claims", "related_content_format": "Ingredient education; sourcing/farmer proof; formulation explanation"},
    {"need_want": "Certification and safety proof", "description": "Customers and brand content both point toward certification-style reassurance as a trust cue.", "signals": ["bpom", "halal", "certification", "institutional", "cpotb", "cpkb", "safety cue"], "related_trust_signal": "BPOM / halal / institutional proof", "related_purchase_barrier": "Safety proof uncertainty", "related_content_format": "Certification proof block; careful claims; official FAQ"},
    {"need_want": "Repeat-purchase reliability", "description": "Customers want products that remain useful enough to reorder.", "signals": ["repeat_purchase", "repeat", "repurchase", "loyalty", "reorder", "langganan"], "related_trust_signal": "Repeat purchase / loyalty language", "related_purchase_barrier": "Uncertain long-term fit", "related_content_format": "Replenishment cues; repeat-review highlights; routine continuity content"},
    {"need_want": "Price / value justification", "description": "Customers want the price, size, bundle, or promo to make sense relative to the perceived benefit.", "signals": ["price_value", "promo", "diskon", "murah", "mahal", "price", "value", "bundle"], "related_trust_signal": "Clear value framing", "related_purchase_barrier": "Price hesitation", "related_content_format": "Bundle logic; trial format; usage-duration explanation"},
    {"need_want": "Where-to-buy and availability clarity", "description": "Customers need a clear purchase path, stock clarity, and location/channel information.", "signals": ["purchase_or_info_request", "where", "link", "stock", "restock", "available", "beli", "buy", "shop", "location"], "related_trust_signal": "Clear purchase path", "related_purchase_barrier": "Where-to-buy uncertainty", "related_content_format": "Pinned FAQ; shop link; comment response; product availability post"},
    {"need_want": "Product usage guidance", "description": "Customers need to understand how to use products and how they fit into a routine.", "signals": ["usage_education", "use demonstration", "how-to", "tutorial", "routine", "cara", "pakai", "use or product knowledge"], "related_trust_signal": "Usage instruction proof", "related_purchase_barrier": "Unclear usage instructions", "related_content_format": "Routine demo; how-to video; product-role label"},
    {"need_want": "Review and social proof before purchase", "description": "Customers use visible reviews, ratings, recommendations, and marketplace proof to reduce risk.", "signals": ["social_proof", "review", "rating", "recommendation", "recommended", "marketplace_social_proof", "buyer satisfaction"], "related_trust_signal": "Review density / recommendation behavior", "related_purchase_barrier": "Low visible proof", "related_content_format": "Review highlights; rating proof; social proof block"},
    {"need_want": "Seller responsiveness", "description": "Customers value seller/service responsiveness as part of transaction confidence.", "signals": ["seller_responsiveness", "responsive seller", "seller", "service", "response"], "related_trust_signal": "Responsive seller / service", "related_purchase_barrier": "Seller service uncertainty", "related_content_format": "Seller response visibility; service reassurance; marketplace FAQ"},
    {"need_want": "Expiry-date reassurance", "description": "Customers need assurance that product freshness and expiry dates are acceptable.", "signals": ["expiry", "expired", "kadaluarsa", "short expiry", "expiry_date_trust"], "related_trust_signal": "Expiry-date visibility", "related_purchase_barrier": "Short-expiry concern", "related_content_format": "Expiry/stock handling statement; product freshness note"},
]

bhob_implications = {
    "Where-to-buy and availability clarity": "Clarify official purchase paths across Instagram bios, website, Tokopedia, Shopee, and retail/store references so interest does not leak after discovery.",
    "Review and social proof before purchase": "Build visible review proof by surfacing customer review highlights, marketplace ratings, testimonial snippets, and post-purchase feedback themes without overstating claims.",
    "Original / authentic product assurance": "Make official-store and authenticity cues more visible on marketplace pages, social profiles, packaging references, and website purchase paths.",
    "Pleasant scent and texture": "Translate sensory experience into product pages and content through scent notes, texture descriptions, ritual-use demos, and review-language highlights.",
    "Safe / gentle / sensitive-skin fit": "Create clearer suitability guidance, ingredient-role explanations, and FAQ content for sensitive-skin or gentle-use concerns.",
    "Reliable shipping and packaging": "Treat packaging and delivery reassurance as part of marketplace trust, not just operations; show safe-packaging cues and respond visibly to delivery concerns.",
    "Ingredient transparency and natural/herbal credibility": "Turn Bali-rooted herbal sourcing, farmer relationships, ingredient roles, and formulation logic into simple educational proof blocks.",
    "Product effectiveness": "Show product benefits through cautious use-case education, routine demos, review themes, and realistic before/after or outcome framing where appropriate.",
    "Price / value justification": "Explain value through usage duration, product quality, sourcing, bundle logic, and trial formats without becoming overly discount-led.",
    "Product usage guidance": "Create simple how-to content, routine placement guidance, product-role labels, and pinned FAQ answers for key products.",
    "Repeat-purchase reliability": "Use repeat-purchase language and replenishment cues to show that products are routine-worthy, not just one-time discovery items.",
    "Seller responsiveness": "Make responsive service visible through marketplace response discipline, FAQ coverage, comment replies, and clear customer-support routes.",
    "Expiry-date reassurance": "Add freshness and expiry reassurance where relevant, especially on marketplace pages and products where shelf-life concern appears.",
    "Certification and safety proof": "Present BPOM, halal, CPOTB/CPKB, and institutional credibility cues in simple customer-facing language without overclaiming medical benefits.",
}

validation_next_steps = {
    "Where-to-buy and availability clarity": "Track where-to-buy questions, link-click behavior if available, and marketplace availability issues.",
    "Review and social proof before purchase": "Track review-generation progress by product and platform, and whether review proof reduces repeated purchase-risk questions.",
    "Original / authentic product assurance": "Monitor authenticity/original-product questions and compare official-store proof blocks against competitors.",
    "Pleasant scent and texture": "Track sensory-language mentions, scent/texture mismatch complaints, and which sensory descriptions appear most persuasive.",
    "Safe / gentle / sensitive-skin fit": "Track sensitive-skin questions, irritation/suitability concerns, and FAQ engagement.",
    "Reliable shipping and packaging": "Track packaging/shipping complaints, damaged/leaking product mentions, and delivery reassurance effectiveness.",
    "Ingredient transparency and natural/herbal credibility": "Track ingredient questions, skepticism toward natural/herbal claims, and engagement with ingredient education content.",
    "Product effectiveness": "Track effectiveness mentions, unclear-benefit questions, and product-use feedback by category.",
    "Price / value justification": "Track price/value complaints, promo sensitivity, bundle interest, and trial-size response.",
    "Product usage guidance": "Track usage questions, routine-related comments, and whether how-to content reduces repeated confusion.",
    "Repeat-purchase reliability": "Track repeat-order mentions, reorder frequency if available, and loyalty/replenishment signals.",
    "Seller responsiveness": "Track seller/service complaints, unanswered questions, response time if available, and recurring service issues.",
    "Expiry-date reassurance": "Track expiry/short-expiry complaints and product freshness questions.",
    "Certification and safety proof": "Test customer comprehension of certification proof and track safety/certification questions.",
}

need_records = []
evidence_for_needs = pd.concat([
    marketplace.assign(evidence_source="marketplace_review"),
    social_comments.assign(evidence_source="social_comment"),
    social_real.assign(evidence_source="social_post"),
], ignore_index=True, sort=False)
for idx, row in evidence_for_needs.iterrows():
    blob = row_text_blob(row, include_text=True)
    for need in need_definitions:
        if any_term(blob, need["signals"]):
            need_records.append({
                "need_want": need["need_want"],
                "description": need["description"],
                "evidence_source": row.get("evidence_source", ""),
                "platform": row.get("platform", ""),
                "brand": row.get("brand", ""),
                "related_trust_signal": need["related_trust_signal"],
                "related_purchase_barrier": need["related_purchase_barrier"],
                "related_content_format": need["related_content_format"],
            })
need_evidence = pd.DataFrame(need_records)
need_counts = need_evidence["need_want"].value_counts()
figures["customer_need_want_frequency"] = plot_bar(need_counts, "Customer Need/Want Frequency Across Real Evidence", "Rows containing need/want signal", "Need / want", "customer_need_want_frequency.png", color="#4E79A7")
need_platform = pd.crosstab(need_evidence["need_want"], need_evidence["platform"])
figures["need_want_by_platform_heatmap"] = plot_heatmap(need_platform, "Need/Want Signals by Platform", "need_want_by_platform_heatmap.png", figsize=(9.5, 8.5))

needs_matrix_rows = []
for need in need_definitions:
    sub = need_evidence[need_evidence["need_want"].eq(need["need_want"])]
    if sub.empty:
        continue
    platform_counts_need = sub["platform"].value_counts()
    brand_counts_need = sub["brand"].value_counts()
    source_counts_need = sub["evidence_source"].value_counts()
    count = int(len(sub))
    needs_matrix_rows.append({
        "need_want": need["need_want"],
        "description": need["description"],
        "evidence_source": "; ".join(f"{pretty_label(k)} ({v})" for k, v in source_counts_need.head(3).items()),
        "strongest_platform": pretty_label(platform_counts_need.index[0]),
        "strongest_brand_or_source": pretty_label(brand_counts_need.index[0]),
        "customer_language_pattern": "; ".join(pretty_label(signal) for signal in need["signals"][:5]),
        "related_trust_signal": need["related_trust_signal"],
        "related_purchase_barrier": need["related_purchase_barrier"],
        "related_content_format": need["related_content_format"],
        "implication_for_BHOB": bhob_implications[need["need_want"]],
        "evidence_rows": count,
        "confidence_level": confidence_from_count(count, sources=len(source_counts_need)),
    })
needs_matrix_df = pd.DataFrame(needs_matrix_rows).sort_values(["evidence_rows", "need_want"], ascending=[False, True])
needs_matrix_df.to_csv(NEEDS_MATRIX_PATH, index=False)


trust_framework_rows = []
trust_signal_definitions = [
    ("Safe packaging / delivery", ["safe packaging", "shipping_packaging", "packing", "delivery", "pengiriman"], "Damage, leakage, and late-delivery risk"),
    ("Original/authentic product assurance", ["original_product_trust", "ori", "original", "authentic", "official"], "Fake or unofficial product concern"),
    ("Expiry-date visibility", ["expiry", "short expiry", "kadaluarsa"], "Freshness and short-expiry concern"),
    ("Seller responsiveness", ["seller_responsiveness", "responsive seller", "seller", "service"], "Seller service uncertainty"),
    ("Ingredient transparency", ["ingredient_trust", "ingredient", "natural", "herbal"], "Vague natural/herbal claim skepticism"),
    ("Sensitive-skin/gentle proof", ["safety_skin_sensitivity", "cocok", "aman", "sensitif", "sensitive"], "Irritation or product-fit concern"),
    ("Product effectiveness", ["effectiveness", "hasil", "efektif", "works"], "Unclear product benefit"),
    ("Repeat purchase", ["repeat_purchase", "repeat", "repurchase", "reorder"], "Uncertain long-term usefulness"),
    ("Review/social proof", ["review", "rating", "recommended", "recommendation", "social_proof"], "Low visible proof before purchase"),
    ("Certification-style proof", ["bpom", "halal", "certification", "institutional", "cpotb", "cpkb"], "Safety and legitimacy concern"),
    ("Usage demonstration", ["use demonstration", "usage_education", "tutorial", "routine", "how-to"], "Unclear usage instructions"),
    ("Price/value clarity", ["price_value", "promo", "diskon", "murah", "mahal", "bundle"], "Price hesitation"),
]
for signal, terms, anxiety in trust_signal_definitions:
    matches = []
    for _, row in evidence_for_needs.iterrows():
        if any_term(row_text_blob(row, include_text=True), terms):
            matches.append(row)
    if matches:
        match_df = pd.DataFrame(matches)
        source_mix = match_df["evidence_source"].value_counts().to_dict()
        brand_mix = match_df["brand"].value_counts().head(3).to_dict()
        platform_mix = match_df["platform"].value_counts().head(3).to_dict()
        count = len(match_df)
    else:
        source_mix, brand_mix, platform_mix, count = {}, {}, {}, 0
    trust_framework_rows.append({
        "trust_signal": signal,
        "anxiety_addressed": anxiety,
        "evidence_rows": count,
        "where_it_appears": "; ".join(f"{pretty_label(k)} ({v})" for k, v in source_mix.items()),
        "platform_skew": "; ".join(f"{pretty_label(k)} ({v})" for k, v in platform_mix.items()),
        "brands_visible": "; ".join(f"{pretty_label(k)} ({v})" for k, v in brand_mix.items()),
        "bhob_use_later": "Use authentically as proof, not as unsupported claim.",
        "confidence_level": confidence_from_count(count, sources=len(source_mix)),
    })
trust_framework_df = pd.DataFrame(trust_framework_rows).sort_values("evidence_rows", ascending=False)
figures["trust_signal_framework_chart"] = plot_bar(trust_framework_df.set_index("trust_signal")["evidence_rows"], "Trust Signal Framework: Evidence Rows", "Rows containing signal", "Trust signal", "trust_signal_framework_chart.png", color="#76B7B2")

barrier_definitions = [
    ("Shipping and packaging risk", ["complaint_late_delivery", "complaint_damage", "shipping delay", "late", "damage", "bocor", "leak", "packing"], "Delivery, leakage, damage, or packaging uncertainty"),
    ("Product suitability uncertainty", ["product not suitable", "irritation", "cocok", "sensitif", "sensitive", "jerawat", "safety_skin_sensitivity"], "Fear the product will not fit skin/body context"),
    ("Price hesitation", ["complaint_price", "price_value", "mahal", "price", "promo", "diskon"], "Unclear value relative to price"),
    ("Authenticity concern", ["ori", "original", "authentic", "original_product_trust", "fake"], "Concern about original/official product status"),
    ("Where-to-buy uncertainty", ["purchase_or_info_request", "where", "link", "stock", "restock", "available", "beli"], "Unclear purchase path, availability, or channel"),
    ("Unclear usage instructions", ["usage", "tutorial", "how-to", "routine", "cara", "pakai"], "Unclear how to use or place product in routine"),
    ("Scent/texture mismatch", ["scent", "wangi", "aroma", "texture", "tekstur", "limited scent longevity"], "Product experience may not match expectation"),
    ("Short expiry / freshness concern", ["expiry", "short expiry", "kadaluarsa"], "Product freshness or expiry-date uncertainty"),
    ("Low visible review proof", ["review", "rating", "marketplace_social_proof", "buyer satisfaction"], "Not enough public proof before purchase"),
    ("Skepticism toward natural/herbal claims", ["natural", "herbal", "ingredient", "skepticism"], "Need proof that natural/herbal claims are meaningful"),
]
barrier_rows = []
for barrier, terms, definition in barrier_definitions:
    matches = []
    for _, row in customer.iterrows():
        blob = row_text_blob(row, include_text=True)
        is_question_or_risk = row.get("sentiment_norm") in {"mixed", "negative"} or str(row.get("primary_theme", "")).lower() in {"purchase_or_info_request", "trust_safety_or_suitability_question"}
        if any_term(blob, terms) or (barrier in {"Where-to-buy uncertainty", "Product suitability uncertainty"} and is_question_or_risk and any_term(blob, terms)):
            matches.append(row)
    match_df = pd.DataFrame(matches)
    count = len(match_df)
    platforms = match_df["platform"].value_counts().head(3).to_dict() if count else {}
    brands = match_df["brand"].value_counts().head(3).to_dict() if count else {}
    barrier_rows.append({
        "purchase_barrier": barrier,
        "definition": definition,
        "evidence_rows": count,
        "affected_platforms": "; ".join(f"{pretty_label(k)} ({v})" for k, v in platforms.items()),
        "visible_brand_sources": "; ".join(f"{pretty_label(k)} ({v})" for k, v in brands.items()),
        "bhob_relevance": "Relevant to BHOB if unresolved in marketplace pages, social answers, or product proof.",
        "confidence_level": confidence_from_count(count, sources=len(platforms)),
    })
barrier_df = pd.DataFrame(barrier_rows).sort_values("evidence_rows", ascending=False)
figures["purchase_barrier_frequency"] = plot_bar(barrier_df.set_index("purchase_barrier")["evidence_rows"], "Purchase Barrier Frequency", "Customer-language rows containing barrier signal", "Barrier", "purchase_barrier_frequency.png", color="#E15759")


# Platform roles, competitor learning, and BHOB gaps.
def top_needs_for_platform(platform, n=4):
    sub = need_evidence[need_evidence["platform"].eq(platform)]
    return "; ".join(sub["need_want"].value_counts().head(n).index) if not sub.empty else "Not directly observed"


platform_role_rows = [
    {"platform": "Instagram", "customer_role": "Brand image, visual positioning, discovery, soft trust, and comment-based questions", "strongest_evidence_type": "Social posts and visible social comments", "strongest_needs_wants_visible": top_needs_for_platform("Instagram"), "trust_signals_visible": "Visual consistency, education cues, social responses, product/category clarity", "limitations": "Instagram post-level likes/views/saves/shares were not visible in canonical evidence", "implication_for_BHOB": "Use Instagram for calm brand clarity, education, and soft trust; do not rank Instagram posts by unavailable engagement metrics", "confidence_level": "Medium"},
    {"platform": "TikTok", "customer_role": "Discovery, short-form hooks, quick education, demos, and lightweight engagement", "strongest_evidence_type": "Social posts with available view metrics plus visible comments", "strongest_needs_wants_visible": top_needs_for_platform("TikTok"), "trust_signals_visible": "Hooks, product demos, ingredient/safety cues, visible views, comment questions", "limitations": "Likes/shares/saves unavailable; views indicate attention, not conversion", "implication_for_BHOB": "Use TikTok for discovery and proof-framing through demos and ingredient/use-case videos", "confidence_level": "Medium"},
    {"platform": "Tokopedia", "customer_role": "Validation, review checking, product trust, authenticity, price/value comparison, and seller proof", "strongest_evidence_type": "Marketplace reviews plus metadata context", "strongest_needs_wants_visible": top_needs_for_platform("Tokopedia"), "trust_signals_visible": "Review text, ratings/review-count metadata, original/expiry/seller cues", "limitations": "Some Tokopedia snippets are truncated; metadata is not customer-language evidence", "implication_for_BHOB": "Treat Tokopedia as a proof-density and validation channel", "confidence_level": "High"},
    {"platform": "Shopee", "customer_role": "Marketplace proof, delivery/packaging validation, price/value sensitivity, repeat purchase proof", "strongest_evidence_type": "Marketplace reviews", "strongest_needs_wants_visible": top_needs_for_platform("Shopee"), "trust_signals_visible": "Packaging, delivery, safety/suitability, repeat purchase, price/value cues", "limitations": "Shopee competitor evidence is strong; BHOB has 0 valid visible Shopee review rows", "implication_for_BHOB": "Build Shopee proof density and operational reassurance before treating it as a strong trust channel", "confidence_level": "High"},
    {"platform": "Website", "customer_role": "Official credibility anchor, product catalog, deeper education, ingredient/certification proof, and purchase-path clarity", "strongest_evidence_type": "Project context; not directly observed as row-level behavioral evidence", "strongest_needs_wants_visible": "Ingredient transparency; certification proof; usage guidance; where-to-buy clarity", "trust_signals_visible": "Official brand proof, certification, founder/farmer story, product education", "limitations": "No direct website behavioral dataset in canonical CSVs", "implication_for_BHOB": "Use website as a proof hub that connects offline credibility to marketplace/social paths", "confidence_level": "Low"},
]
platform_role_df = pd.DataFrame(platform_role_rows)
platform_role_df.to_csv(PLATFORM_ROLE_PATH, index=False)
platform_role_report_df = platform_role_df[["platform", "customer_role", "strongest_evidence_type", "implication_for_BHOB", "confidence_level"]].copy()
platform_role_report_df.columns = ["Platform", "Customer role", "Strongest evidence type", "BHOB implication", "Confidence"]
platform_role_appendix_df = platform_role_df.rename(columns={
    "platform": "Platform",
    "customer_role": "Customer role",
    "strongest_evidence_type": "Strongest evidence type",
    "strongest_needs_wants_visible": "Strongest needs/wants visible",
    "trust_signals_visible": "Trust signals visible",
    "limitations": "Limitations",
    "implication_for_BHOB": "BHOB implication",
    "confidence_level": "Confidence",
})
platform_role_evidence_df = platform_role_appendix_df[["Platform", "Customer role", "Strongest evidence type", "Strongest needs/wants visible", "Confidence"]].copy()
platform_role_caveat_df = platform_role_appendix_df[["Platform", "Limitations", "BHOB implication", "Confidence"]].copy()

competitor_learning_rows = [
    {"brand": "Sensatia Botanicals", "market_learning": "Premium natural skincare trust is supported by strong review proof, routine/product clarity, suitability cues, and sensory language.", "visible_strength": "High marketplace review density and strong skin/body-care category navigation cues.", "BHOB_can_borrow": "Need-based product education, sensitive-skin reassurance, review proof surfacing, and product/category clarity.", "BHOB_should_avoid": "Copying premium skincare language without BHOB's own herbal/Bali specificity.", "confidence_level": "High"},
    {"brand": "Utama Spice", "market_learning": "Herbal/natural credibility becomes more persuasive when tied to practical use cases, aromatherapy, scent, oils, and everyday utility.", "visible_strength": "Strong sensory and herbal-use review language plus sustainability/community content patterns.", "BHOB_can_borrow": "Ingredient storytelling, calm product demos, practical herbal use cases, and sourcing/community proof.", "BHOB_should_avoid": "Vague nature imagery or unsupported wellness claims.", "confidence_level": "High"},
    {"brand": "The Body Shop Indonesia", "market_learning": "High-frequency retail visibility creates recognition and proof, but marketplace operations still affect premium trust.", "visible_strength": "Large public proof base, campaign visibility, retail familiarity, and promotional cadence.", "BHOB_can_borrow": "Category clarity, retail proof discipline, review visibility, and operational reassurance.", "BHOB_should_avoid": "Overly aggressive promotional cadence or copying mass-retail campaign style too directly.", "confidence_level": "High"},
    {"brand": "BHOB", "market_learning": "BHOB has strong authentic offline assets but low public digital customer-language and marketplace proof density in the sampled evidence.", "visible_strength": "Bali-rooted herbal credibility, certification context, farmer/ingredient authenticity, and social-post presence.", "BHOB_can_borrow": "Turn offline credibility into visible digital proof through education, certification, sourcing, marketplace proof, and calm demos.", "BHOB_should_avoid": "Assuming offline credibility automatically transfers into online trust without review and proof infrastructure.", "confidence_level": "Medium"},
]
competitor_learning_df = pd.DataFrame(competitor_learning_rows)
competitor_learning_report_df = competitor_learning_df.rename(columns={"brand": "Brand", "market_learning": "Market learning", "visible_strength": "Visible strength", "BHOB_can_borrow": "Borrow", "BHOB_should_avoid": "Avoid", "confidence_level": "Confidence"})
competitor_learning_appendix_df = competitor_learning_report_df[["Brand", "Market learning", "Visible strength", "Confidence"]].copy()

borrow_avoid_df = competitor_learning_df[["brand", "BHOB_can_borrow", "BHOB_should_avoid", "confidence_level"]].copy()
borrow_avoid_df.columns = ["Source", "Borrow for BHOB", "Avoid for BHOB", "Confidence"]

gap_rows = [
    {"gap": "Marketplace review density", "description": "BHOB has only 4 real marketplace review rows and 0 valid Shopee review rows in the sampled evidence.", "evidence_source": "Marketplace reviews and Shopee collection summary", "why_it_matters": "Low visible reviews reduce pre-purchase proof for skeptical marketplace buyers.", "severity": 5, "confidence_level": "High", "validate_next": "Track review-generation progress by platform and product."},
    {"gap": "Marketplace proof density", "description": "Competitors have substantially more visible review/rating/sold-volume proof, especially in Tokopedia metadata.", "evidence_source": "Marketplace metadata and review counts", "why_it_matters": "Customers use visible proof density to reduce perceived risk.", "severity": 5, "confidence_level": "High", "validate_next": "Benchmark PDP proof elements and review visibility against competitors."},
    {"gap": "Customer comment density", "description": "BHOB has sparse social comment evidence versus competitors.", "evidence_source": "Social comments", "why_it_matters": "Fewer visible questions/reactions reduce learnings and social proof.", "severity": 4, "confidence_level": "High", "validate_next": "Monitor comment themes and response opportunities by account."},
    {"gap": "Platform role clarity", "description": "BHOB's public social presence is split across accounts and has less obvious role differentiation.", "evidence_source": "Social post account/platform coverage", "why_it_matters": "Customers may not know which channel provides education, proof, or purchase path.", "severity": 4, "confidence_level": "Medium", "validate_next": "Audit account roles and customer navigation paths."},
    {"gap": "Offline-to-online credibility transfer", "description": "BHOB has strong offline/certification assets but limited visible customer-language proof online.", "evidence_source": "Project context plus low BHOB review/comment rows", "why_it_matters": "Credibility must be translated into digital proof before STP can rely on it.", "severity": 5, "confidence_level": "Medium", "validate_next": "Test proof blocks around BPOM/halal/farmer/ingredient assets."},
    {"gap": "Product education clarity", "description": "Category evidence shows strong need for usage, suitability, and ingredient explanation.", "evidence_source": "Needs/wants and trust-signal mapping", "why_it_matters": "Natural/herbal value needs translation into use cases and routines.", "severity": 4, "confidence_level": "Medium", "validate_next": "Measure FAQ/comment reduction after product education improvements."},
    {"gap": "Safety/certification proof visibility", "description": "Certification-style proof appears important but must be made visible and understandable.", "evidence_source": "Trust signal framework and project context", "why_it_matters": "Certification can reduce safety and authenticity anxiety if presented clearly.", "severity": 4, "confidence_level": "Medium", "validate_next": "Test customer comprehension of BPOM/halal/CPOTB/CPKB proof cues."},
    {"gap": "TikTok discoverability and proof-framing", "description": "TikTok has available view metrics and visible discovery role, but BHOB comment density remains sparse.", "evidence_source": "TikTok posts, views, comments", "why_it_matters": "TikTok can expose BHOB to discovery audiences but should not be treated as conversion proof alone.", "severity": 3, "confidence_level": "Medium", "validate_next": "Track views by hook/content type and related comment questions."},
    {"gap": "Where-to-buy clarity", "description": "Social comments and purchase-info signals show channel/availability questions in the category.", "evidence_source": "Social comments and need/want mapping", "why_it_matters": "Interest can leak if purchase path is unclear.", "severity": 3, "confidence_level": "Medium", "validate_next": "Track where-to-buy questions and link-click paths."},
    {"gap": "Price/value framing", "description": "Price/value appears as a recurring but not dominant need; premium/herbal value needs explanation.", "evidence_source": "Price/value theme, complaints, purchase signals", "why_it_matters": "BHOB should justify value without becoming discount-led.", "severity": 3, "confidence_level": "Medium", "validate_next": "Test bundles, trial sizes, and usage-duration framing."},
]
gap_df = pd.DataFrame(gap_rows).sort_values(["severity", "gap"], ascending=[False, True])
gap_df.to_csv(GAP_MATRIX_PATH, index=False)
figures["bhob_gap_severity_chart"] = plot_bar(gap_df.set_index("gap")["severity"], "BHOB Market Gap Severity", "Severity (1 low - 5 high)", "Gap", "bhob_gap_severity_chart.png", color="#E15759")

info_need_rows = [
    ("Review volume by platform", "Marketplace pages", "Weekly/monthly", "Shows proof-density growth", "Marketplace improvement and review-generation planning", 5, "High"),
    ("Review rating trend", "Tokopedia/Shopee", "Monthly", "Detects satisfaction or operational issues", "Marketplace trust management", 4, "High"),
    ("Review theme trend", "Review text coding", "Monthly", "Shows changing needs and anxieties", "Content proof and product-page updates", 5, "High"),
    ("Repeat purchase mentions", "Review text", "Monthly", "Signals routine reliability", "Replenishment and loyalty hypotheses", 4, "Medium"),
    ("Sensitive-skin questions", "Social comments/reviews", "Weekly/monthly", "Shows fit/safety uncertainty", "FAQ and product education", 5, "High"),
    ("Where-to-buy questions", "Social comments", "Weekly", "Shows purchase-path friction", "Social-to-marketplace bridge", 5, "High"),
    ("Price/value complaints", "Reviews/comments", "Monthly", "Shows value-framing pressure", "Bundle/trial/value communication", 4, "Medium"),
    ("Ingredient questions", "Social comments/reviews", "Monthly", "Shows proof need around herbal/natural claims", "Ingredient education and certification proof", 4, "Medium"),
    ("Packaging/shipping complaints", "Marketplace reviews", "Weekly/monthly", "Shows operational trust risk", "Marketplace operations and PDP reassurance", 5, "High"),
    ("Original/authentic concerns", "Marketplace reviews/comments", "Monthly", "Shows official-product risk perception", "Official-store proof and authenticity cues", 4, "Medium"),
    ("Content performance by pillar", "Social post metrics", "Monthly", "Shows visibility by content type where metrics exist", "Content pillar development", 4, "Medium"),
    ("Social comment themes", "Instagram/TikTok comments", "Weekly/monthly", "Shows customer questions and reactions", "FAQ, content response, product education", 5, "High"),
    ("TikTok view patterns by content type", "TikTok views", "Weekly/monthly", "Shows attention patterns, not conversion", "Discovery content testing", 4, "Medium"),
    ("TikTok hook performance", "TikTok views/comments", "Monthly", "Shows which hooks earn visibility", "Short-form content iteration", 4, "Medium"),
    ("Product-page proof completeness", "Marketplace/website audit", "Monthly", "Shows whether trust cues are visible", "PDP optimization and proof architecture", 5, "High"),
    ("Online availability questions", "Social comments/marketplace", "Weekly/monthly", "Shows stock or channel friction", "Availability and purchase-path clarity", 4, "Medium"),
]
info_needs_df = pd.DataFrame(info_need_rows, columns=["information_need_metric", "source", "collection_frequency", "why_it_matters", "decision_supported", "priority_score", "confidence_priority"])
info_needs_df["effort_score"] = [3, 3, 4, 4, 3, 2, 3, 3, 3, 3, 4, 3, 3, 4, 4, 3]
confidence_rank = {"High": 0, "Medium": 1, "Low": 2}
confidence_colors = {"High": "#4C9A2A", "Medium": "#F28E2B", "Low": "#E15759"}
info_needs_ranked = info_needs_df.assign(confidence_rank=info_needs_df["confidence_priority"].map(confidence_rank)).sort_values(["priority_score", "effort_score", "confidence_rank", "information_need_metric"], ascending=[False, True, True, True]).copy()
bar_colors = info_needs_ranked["confidence_priority"].map(confidence_colors)
fig, ax = plt.subplots(figsize=(11.6, 8.1))
y_pos = np.arange(len(info_needs_ranked))
ax.barh(y_pos, info_needs_ranked["priority_score"], color=bar_colors)
ax.set_yticks(y_pos)
ax.set_yticklabels([wrap_chart_label(v, 32) for v in info_needs_ranked["information_need_metric"]])
ax.invert_yaxis()
ax.set_xlabel("Priority score (1 low - 5 high)")
ax.set_ylabel("Information need")
ax.set_xlim(0, 6.1)
for i, (_, r) in enumerate(info_needs_ranked.iterrows()):
    ax.text(r["priority_score"] + 0.06, i, f"P{int(r['priority_score'])} / E{int(r['effort_score'])} / {r['confidence_priority']}", va="center", fontsize=8)
legend_handles = [Patch(facecolor=confidence_colors[level], label=f"{level} confidence") for level in ["High", "Medium", "Low"]]
ax.legend(handles=legend_handles, title="Bar color", loc="lower right", frameon=True)
ax.grid(axis="x", alpha=0.25)
ax.grid(axis="y", visible=False)
ax.set_title("Ranked Marketing Information Needs")
fig.subplots_adjust(left=0.34, right=0.90, top=0.92, bottom=0.08)
figures["marketing_information_needs_priority_ranked"] = savefig("marketing_information_needs_priority_ranked.png")


# Additional summary tables.
evidence_summary_df = pd.DataFrame([
    ["Social posts CSV", len(social), len(social_real), len(social_targets), "Brand communication, content supply, TikTok views where available"],
    ["Comments/reviews CSV", len(comments), len(customer), len(metadata) + len(comment_targets), "Customer-language evidence, marketplace reviews, social questions/reactions"],
], columns=["Dataset", "Total rows", "Real evidence rows", "Non-evidence/context rows", "Best suited for"])

record_type_summary_df = evidence_composition["record_type"].value_counts().rename_axis("Record type").reset_index(name="Rows")
record_type_summary_df["Record type"] = record_type_summary_df["Record type"].map(pretty_label)

engagement_availability_text = "Instagram post-level engagement metrics were not visible in the canonical evidence, so Instagram content is analyzed by content supply, format, category, and comment evidence rather than engagement ranking. TikTok views are available for a subset of TikTok post rows and are interpreted as visibility/attention, not conversion or preference."

top_tiktok_table = pd.DataFrame()
if tiktok_view_analysis_possible:
    top_tiktok_table = top_tiktok[["brand", "views_num", "content_category", "strategic_purpose", "post_type", "key_message"]].copy()
    top_tiktok_table["brand"] = top_tiktok_table["brand"].map(pretty_label)
    top_tiktok_table["content_category"] = top_tiktok_table["content_category"].map(pretty_label)
    top_tiktok_table["strategic_purpose"] = top_tiktok_table["strategic_purpose"].map(pretty_label)
    top_tiktok_table["post_type"] = top_tiktok_table["post_type"].map(pretty_label)
    top_tiktok_table["views_num"] = top_tiktok_table["views_num"].map(lambda x: f"{x:,.0f}")
    top_tiktok_table["key_message"] = top_tiktok_table["key_message"].map(lambda x: truncate(x, 90))
    top_tiktok_table.columns = ["Brand", "Views", "Content category", "Strategic purpose", "Post type", "Key message"]

need_matrix_evidence_df = needs_matrix_df[["need_want", "description", "evidence_rows", "evidence_source", "strongest_platform", "strongest_brand_or_source", "confidence_level"]].copy()
need_matrix_evidence_df.columns = ["Need / Want", "Description", "Evidence Rows", "Evidence Source", "Strongest Platform", "Strongest Brand / Source", "Confidence"]
need_matrix_mapping_df = needs_matrix_df[["need_want", "customer_language_pattern", "related_trust_signal", "related_purchase_barrier", "related_content_format"]].copy()
need_matrix_mapping_df.columns = ["Need / Want", "Customer-Language Pattern", "Related Trust Signal", "Related Barrier", "Related Content Format"]
need_matrix_implication_df = needs_matrix_df[["need_want", "implication_for_BHOB", "confidence_level"]].copy()
need_matrix_implication_df["what_to_validate_next"] = need_matrix_implication_df["need_want"].map(validation_next_steps)
need_matrix_implication_df = need_matrix_implication_df[["need_want", "implication_for_BHOB", "what_to_validate_next", "confidence_level"]]
need_matrix_implication_df.columns = ["Need / Want", "BHOB Implication", "What to Validate Next", "Confidence"]
need_matrix_main_df = needs_matrix_df[["need_want", "evidence_rows", "evidence_source", "strongest_platform", "related_trust_signal", "related_purchase_barrier", "confidence_level"]].copy()
need_matrix_main_df.columns = ["Need / want", "Evidence rows", "Evidence source", "Strongest platform", "Related trust signal", "Related barrier", "Confidence"]

trust_framework_appendix_df = trust_framework_df[["trust_signal", "anxiety_addressed", "evidence_rows", "where_it_appears", "platform_skew", "confidence_level"]].copy()
trust_framework_appendix_df.columns = ["Trust signal", "Anxiety addressed", "Evidence rows", "Where it appears", "Platform skew", "Confidence"]
trust_framework_main_df = trust_framework_df[["trust_signal", "anxiety_addressed", "evidence_rows", "where_it_appears", "confidence_level"]].copy()
trust_framework_main_df.columns = ["Trust signal", "Anxiety addressed", "Evidence rows", "Where it appears", "Confidence"]

barrier_appendix_df = barrier_df[["purchase_barrier", "definition", "evidence_rows", "affected_platforms", "bhob_relevance", "confidence_level"]].copy()
barrier_appendix_df.columns = ["Barrier", "Definition", "Evidence rows", "Affected platforms", "BHOB relevance", "Confidence"]
barrier_main_df = barrier_df[["purchase_barrier", "definition", "evidence_rows", "affected_platforms", "confidence_level"]].copy()
barrier_main_df.columns = ["Barrier", "Definition", "Evidence rows", "Affected platforms", "Confidence"]

gap_appendix_df = gap_df[["gap", "description", "evidence_source", "why_it_matters", "severity", "confidence_level", "validate_next"]].copy()
gap_appendix_df.columns = ["Gap", "Description", "Evidence source", "Why it matters", "Severity", "Confidence", "What to validate next"]
gap_main_df = gap_df[["gap", "severity", "confidence_level", "why_it_matters"]].copy()
gap_main_df.columns = ["Gap", "Severity", "Confidence", "Why it matters"]

info_needs_appendix_df = info_needs_df[["information_need_metric", "source", "collection_frequency", "decision_supported", "priority_score", "effort_score", "confidence_priority"]].copy()
info_needs_appendix_df.columns = ["Information need / metric", "Source", "Frequency", "Decision supported", "Priority", "Effort", "Confidence"]
info_needs_main_df = info_needs_df.sort_values(["priority_score", "effort_score", "confidence_priority", "information_need_metric"], ascending=[False, True, True, True]).head(10)[["information_need_metric", "source", "collection_frequency", "priority_score", "effort_score", "decision_supported"]].copy()
info_needs_main_df.columns = ["Information need / metric", "Source", "Frequency", "Priority", "Effort", "Decision supported"]

chart_metadata = {
    "evidence_composition_platform_record_type": ("Evidence composition by platform and record type", "Marketplace landscape"),
    "platform_brand_evidence_heatmap": ("Real evidence rows by platform and brand", "Marketplace landscape"),
    "marketplace_review_volume_brand_platform": ("Marketplace review volume by brand and platform", "Marketplace landscape"),
    "marketplace_sentiment_brand_platform": ("Marketplace sentiment by brand and platform", "Marketplace landscape"),
    "top_marketplace_review_themes": ("Top marketplace review themes", "Marketplace landscape"),
    "marketplace_theme_by_platform_heatmap": ("Marketplace themes by platform", "Marketplace landscape"),
    "marketplace_theme_by_brand_heatmap": ("Marketplace themes by brand", "Marketplace landscape"),
    "marketplace_complaint_type_frequency": ("Marketplace complaint type frequency", "Marketplace landscape"),
    "marketplace_trust_signal_frequency": ("Marketplace trust signal frequency", "Marketplace landscape"),
    "marketplace_purchase_signal_frequency": ("Marketplace purchase signal frequency", "Marketplace landscape"),
    "tokopedia_metadata_review_volume": ("Tokopedia metadata review volume context", "Marketplace landscape"),
    "tokopedia_metadata_sold_volume": ("Tokopedia metadata sold volume context", "Marketplace landscape"),
    "customer_need_want_frequency": ("Customer need/want frequency", "Customer needs/wants map"),
    "need_want_by_platform_heatmap": ("Need/want signals by platform", "Customer needs/wants map"),
    "trust_signal_framework_chart": ("Trust signal framework evidence rows", "Trust signal framework"),
    "purchase_barrier_frequency": ("Purchase barrier frequency", "Purchase barriers"),
    "social_post_count_platform_brand": ("Social post count by platform and brand", "Social content analysis"),
    "social_content_category_distribution": ("Social content category distribution", "Social content analysis"),
    "social_content_category_by_brand_heatmap": ("Social content category by brand", "Social content analysis"),
    "social_strategic_purpose_by_brand": ("Social strategic purpose by brand", "Social content analysis"),
    "social_trust_signal_used_by_brand": ("Social trust signals used by brand", "Social content analysis"),
    "tiktok_views_distribution": ("TikTok views distribution", "Social content analysis"),
    "top_tiktok_posts_by_views": ("Top TikTok posts by visible views", "Social content analysis"),
    "tiktok_views_by_content_category": ("Median TikTok views by content category", "Social content analysis"),
    "tiktok_views_by_brand": ("Median TikTok views by brand", "Social content analysis"),
    "tiktok_views_by_strategic_purpose": ("Median TikTok views by strategic purpose", "Social content analysis"),
    "tiktok_views_by_post_type": ("Median TikTok views by post type", "Social content analysis"),
    "social_comment_theme_distribution": ("Social comment theme distribution", "Social content analysis"),
    "social_comment_theme_by_platform": ("Social comment themes by platform", "Social content analysis"),
    "captured_comments_by_content_category": ("Captured social comments by content category", "Social content analysis"),
    "bhob_gap_severity_chart": ("BHOB market gap severity", "BHOB market gap assessment"),
    "marketing_information_needs_priority_ranked": ("Ranked marketing information needs", "Marketing information needs"),
}
chart_list_rows = []
for chart_number, (key, path) in enumerate([(k, v) for k, v in figures.items() if v], start=1):
    title, section = chart_metadata.get(key, (pretty_label(key), "Appendix"))
    chart_list_rows.append({"Chart number": chart_number, "Chart title": title, "File name": Path(path).name, "Section used": section})
chart_list_df = pd.DataFrame(chart_list_rows)


methodology_md = f"""# BHOB Marketplace and Customer Needs/Wants Methodology

Date: 2026-05-17

## Purpose

This companion note documents the methods used for Report 2: Marketplace and Customers' Needs/Wants Mapping. The report is an aggregate, anonymized, evidence-based synthesis of public digital marketplace, social content, and comment/review evidence. It prepares later STP and strategy work, but it does not create a final strategy or implementation roadmap.

## Canonical Data Sources

- `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv`
- `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv`
- Context reports in `01_outputs/reports/` were used only to validate collection limitations and evidence interpretation.

## Inclusion and Exclusion Rules

- Included as real evidence: `social_post`, `social_comment`, and `marketplace_review` rows.
- Customer-language analysis uses `social_comment` and `marketplace_review` rows only.
- Brand communication/content-supply analysis uses `social_post` rows.
- `collection_target` rows are excluded from evidence counts, customer-language analysis, sentiment analysis, needs/wants mapping, and market gap assessment.
- `marketplace_metadata` rows are excluded from customer-language evidence and used only as proof-density context for rating/review/sold-volume comparisons.

## Evidence Counts

| Evidence Type | Rows |
|---|---:|
| Social posts | {len(social_real)} |
| Marketplace reviews | {len(marketplace)} |
| Social comments | {len(social_comments)} |
| Marketplace metadata rows, context only | {len(metadata)} |
| Collection target rows, excluded | {len(social_targets) + len(comment_targets)} |

## Engagement Metric Treatment

Instagram post-level engagement metrics were not visible in the canonical evidence. TikTok views were parsed only where valid numeric values were available. Views are interpreted as visibility/attention, not conversion or preference. Likes, saves, comments, and shares are unavailable for post-level ranking in the canonical social-post data.

## Needs/Wants Mapping

Needs/wants are derived from recurring signals in themes, trust signals, purchase signals, complaint types, social comment themes, social post categories, trust-signal-used fields, and customer-language tokens. Each need/want is retained only if it appears in the sampled evidence.

## Confidence Rubric

- High confidence: supported by many rows, multiple platforms, and/or repeated across brands.
- Medium confidence: supported by one strong platform or repeated examples, but not universally.
- Low confidence: based on limited rows, uneven brand coverage, missing metrics, or exploratory interpretation.

## Privacy Boundary

- No individual OSINT was performed.
- No individual user profiles were inspected.
- No individual customer handles are included in report outputs.
- No sensitive attributes are inferred.
- No identities are linked across platforms.
"""
METHODOLOGY_PATH.write_text(methodology_md, encoding="utf-8")


tex = rf"""
\documentclass[11pt]{{article}}
\usepackage[utf8]{{inputenc}}
\usepackage[a4paper,margin=0.75in]{{geometry}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{longtable}}
\usepackage{{array}}
\usepackage{{float}}
\usepackage{{xcolor}}
\usepackage{{hyperref}}
\usepackage{{caption}}
\usepackage{{enumitem}}
\usepackage{{pdflscape}}
\graphicspath{{{{../figures/marketplace_needs_wants/}}}}
\hypersetup{{colorlinks=true, linkcolor=blue, urlcolor=blue}}
\setlength{{\parskip}}{{0.55em}}
\setlength{{\parindent}}{{0pt}}
\setlength{{\emergencystretch}}{{2em}}
\hyphenpenalty=5000
\exhyphenpenalty=5000
\sloppy
\captionsetup{{font=small, labelfont=bf}}
\newcommand{{\confidence}}[1]{{\textbf{{#1 confidence}}}}

\title{{\textbf{{Marketplace and Customers' Needs/Wants Mapping}}\\\large Phase 2 Evidence Report for BHOB}}
\author{{BHOB Marketplace Analysis Project}}
\date{{2026-05-17}}

\begin{{document}}
\maketitle
\begin{{center}}
\fbox{{\parbox{{0.9\linewidth}}{{\textbf{{Evidence boundary:}} This report is aggregate, anonymized, and pattern-based. It does not profile individuals, inspect user accounts, infer sensitive personal attributes, or connect identities across platforms. Collection-target rows are excluded from evidence. Marketplace metadata is used only as proof-density context, not as individual customer language.}}}}
\end{{center}}
\newpage
\tableofcontents
\newpage

\section{{Executive Summary}}
This report answers a different question from Report 1. Report 1 identified Indonesian category customer archetypes. Report 2 maps what the marketplace appears to require: the needs customers express, the wants they respond to, the fears and purchase barriers they signal, the proof they compare, and the platform dynamics BHOB should understand before STP and strategy work.

This report should be read as a market requirements map, not a campaign plan. It identifies what future STP, positioning, marketplace improvement, and content decisions must account for; it does not prescribe the final strategy.

Within the sampled evidence, the strongest market-level pattern is that customers do not only evaluate product benefits. They evaluate proof systems: review density, safe packaging, original-product assurance, suitability cues, sensory evidence, usage clarity, seller responsiveness, price/value logic, and visible purchase paths. This is especially visible in marketplace reviews, which provide richer post-purchase evidence than social comments.

\textbf{{Top needs/wants.}} The strongest recurring needs/wants are reliable shipping and packaging, safety/sensitive-skin fit, product effectiveness, original/authentic product assurance, pleasant scent and texture, ingredient transparency, repeat-purchase reliability, price/value justification, where-to-buy clarity, and usage guidance. \confidence{{High to Medium}}

\textbf{{Marketplace dynamics.}} Shopee and Tokopedia serve as validation environments. Shopee contributes large-volume competitor review proof with heavy packaging, sensory, safety/suitability, repeat, and price/value language. Tokopedia contributes review evidence plus metadata context around ratings, review count, sold volume, authenticity, expiry, and seller responsiveness. \confidence{{High}}

\textbf{{Platform roles.}} Instagram is best read as brand image, content supply, and soft-trust evidence because post-level engagement metrics were not visible. TikTok is the strongest post-reaction dataset where views are available, but views indicate visibility/attention, not conversion. Tokopedia and Shopee are stronger for trust validation and post-purchase anxieties. \confidence{{Medium to High}}

\textbf{{Content reaction.}} TikTok view analysis is possible where view metrics are available. High-view posts should be interpreted as high visibility, not proof of purchase intent. Instagram post-level engagement ranking is unavailable, so Instagram is analyzed by content mix, format, category, trust cues, and captured comment themes. \confidence{{Medium}}

\textbf{{BHOB's main market gap.}} BHOB's issue should not be framed as product failure. The evidence points to a public digital proof-density gap: low visible marketplace review volume, low public customer-language density, and an underdeveloped bridge between offline credibility and online trust. \confidence{{High}}

\textbf{{What this means for STP preparation.}} Before final segmentation, targeting, positioning, and strategy, BHOB should understand which proof needs matter most by platform: suitability proof, operational trust, original-product reassurance, ingredient/certification credibility, sensory translation, review generation, and clear social-to-marketplace purchase paths.

\section{{Evidence Base and Methodology}}
The analysis uses only canonical repository files. The primary datasets are the social-post CSV and the comments/reviews CSV. The workbook and context reports were used only to validate interpretation and known collection limitations.

{latex_table_from_df(evidence_summary_df)}

\subsection{{Evidence Streams and Best Uses}}
\begin{{itemize}}[leftmargin=*]
\item \textbf{{Marketplace reviews}} are best for post-purchase proof, customer needs/wants, anxieties, operational trust, product suitability, sensory experience, price/value, and repeat-purchase language.
\item \textbf{{Social comments}} are best for discovery, questions, lightweight reactions, information needs, and purchase-path ambiguity.
\item \textbf{{Social posts}} are best for brand communication supply, content format, trust cues, content pillars, and where TikTok views are available, visibility patterns.
\item \textbf{{Marketplace metadata}} is best for proof-density context such as rating, sold-volume, and review-count comparison. It is not individual customer-language evidence.
\end{{itemize}}

\subsection{{Coverage and Metric Availability}}
{latex_table_from_df(record_type_summary_df)}

{latex_table_from_df(metric_availability_df)}

{latex_escape(engagement_availability_text)}

Needs/wants were mapped by combining coded themes, trust signals, purchase signals, complaint types, social comment themes, social post categories, trust-signal-used fields, and recurring customer-language terms. Each matrix entry includes a confidence rating. High confidence means broad support across many rows and/or multiple platforms. Medium confidence means repeated support but narrower coverage. Low confidence means sparse, uneven, or exploratory evidence.

\section{{Marketplace Landscape}}
Marketplace reviews are the strongest evidence stream for customer needs/wants because they sit closest to actual purchase and product use. They reveal what customers validate after buying: shipping, packaging, product fit, scent/texture, effectiveness, seller response, authenticity, expiry, price/value, and repeat purchase.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{evidence_composition_platform_record_type.png}}
\caption{{Business question: What evidence types and platforms make up the dataset? Marketplace reviews dominate customer-language evidence, while social posts and comments support content and discovery analysis.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{platform_brand_evidence_heatmap.png}}
\caption{{Business question: Which brands and platforms have enough evidence for comparison? Competitor evidence is much denser than BHOB customer-language evidence.}}
\end{{figure}}

The platform/brand evidence map shows why this report uses competitor evidence as category learning. BHOB is present in brand-owned social posts, but has sparse public customer-language evidence. That makes marketplace proof-density itself a market finding.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{marketplace_review_volume_brand_platform.png}}
\caption{{Business question: Where is visible marketplace review proof strongest? Shopee contributes strong competitor review volume, while BHOB remains underrepresented.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{marketplace_sentiment_brand_platform.png}}
\caption{{Business question: How does sentiment vary by marketplace and brand? Sentiment is useful, but the richer diagnostic value comes from mixed reviews and complaint themes.}}
\end{{figure}}

Shopee appears especially useful for competitor review depth and operational trust signals. Tokopedia adds both review language and metadata proof-density context. BHOB's low review visibility should be treated as a trust and availability/proof-density gap, not evidence of product failure.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{top_marketplace_review_themes.png}}
\caption{{Business question: Which needs/wants are strongest in marketplace reviews? Packaging, safety/suitability, sensory language, effectiveness, repeat purchase, and price/value dominate the evidence.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{marketplace_theme_by_platform_heatmap.png}}
\caption{{Business question: Do Tokopedia and Shopee reveal different needs? The platform heatmap shows where review themes concentrate by marketplace.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{marketplace_theme_by_brand_heatmap.png}}
\caption{{Business question: Which brands carry which marketplace themes? Competitor themes should be read as category evidence, not BHOB-specific proof.}}
\end{{figure}}

Marketplace themes show that customers validate both product and transaction. Product-effectiveness and sensory needs sit alongside packaging, authenticity, seller responsiveness, and delivery. This means BHOB's future marketplace work should treat PDP proof, review density, and fulfillment reassurance as part of the customer value proposition.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{marketplace_complaint_type_frequency.png}}
\caption{{Business question: What blocks or weakens purchase confidence? Complaint patterns highlight delivery, damage/leakage, price, mismatch, suitability, and service risks.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{marketplace_trust_signal_frequency.png}}
\caption{{Business question: What proof reduces marketplace anxiety? Safety/suitability, authenticity, ingredient trust, expiry visibility, and delivery reassurance recur.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{marketplace_purchase_signal_frequency.png}}
\caption{{Business question: What buying signals appear in reviews? Repeat purchase, recommendation behavior, trial/purchase intent, and price/value evaluation are visible signals.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{tokopedia_metadata_review_volume.png}}
\caption{{Business question: How large is the visible Tokopedia proof-density gap? Metadata rows are context only, but they show large competitor review-count advantages.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{tokopedia_metadata_sold_volume.png}}
\caption{{Business question: How large is the visible sold-volume context gap? Sold-volume metadata is not customer language, but it contextualizes marketplace proof density.}}
\end{{figure}}

\section{{Customer Needs/Wants Map}}
The needs/wants matrix translates themes, comments, reviews, trust signals, complaints, and content categories into market-level customer requirements. These are not personas. They are the marketplace proof needs and information needs that customers appear to bring to the category.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{customer_need_want_frequency.png}}
\caption{{Business question: Which customer needs/wants appear most often across real evidence? The chart combines review, comment, and post signals.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{need_want_by_platform_heatmap.png}}
\caption{{Business question: Where do needs/wants appear by platform? Marketplace platforms concentrate validation needs, while social platforms reveal discovery and information needs.}}
\end{{figure}}

The needs/wants map shows that product and proof are inseparable. Customers want products that are effective, suitable, sensory, natural/herbal, and worth the price; they also need proof that buying online is safe, authentic, fresh, and easy.

{latex_table_from_df(need_matrix_main_df.head(12), widths=[0.16, 0.09, 0.15, 0.12, 0.16, 0.15, 0.09])}

\section{{Trust Signal Framework}}
Trust signals are the marketplace's risk-reduction mechanisms. They answer anxieties that customers express directly or indirectly: Will it suit me? Is it original? Will it arrive safely? Is it worth the price? Is the natural/herbal claim credible?

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{trust_signal_framework_chart.png}}
\caption{{Business question: Which trust signals appear most often? Trust is built through operational proof, product proof, social proof, and clarity.}}
\end{{figure}}

{latex_table_from_df(trust_framework_main_df.head(12), widths=[0.20, 0.25, 0.08, 0.31, 0.09])}

For BHOB, the implication is not to use every trust signal everywhere. It is to choose proof cues that are authentic to BHOB: certification, Bali sourcing/farmer proof, ingredient transparency, gentle/suitability guidance, product demos, marketplace review proof, and clear purchase paths.

\section{{Purchase Barriers and Anxieties}}
Purchase barriers come from complaint types, mixed/negative sentiment rows, question themes, price/value language, and purchase-info requests. These barriers matter because they show where interest can fail to become trial or repeat purchase.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{purchase_barrier_frequency.png}}
\caption{{Business question: Which anxieties and barriers appear most often? Shipping, suitability, price/value, authenticity, where-to-buy, and usage clarity recur as risk areas.}}
\end{{figure}}

{latex_table_from_df(barrier_main_df, widths=[0.18, 0.30, 0.08, 0.27, 0.09])}

The strongest caution is that complaints are not simply negative sentiment. They reveal proof requirements. A customer who mentions damaged packaging or a late delivery is also saying what must be reassured before the next purchase.

\section{{Social Content and Post Reaction Analysis}}
Social posts show what brands are supplying to the market: content categories, strategic purpose, trust cues, visual style, and calls to action. Social comments show visible reaction and questions. Engagement metrics are uneven, so the report separates available TikTok view analysis from Instagram content-supply analysis.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{social_post_count_platform_brand.png}}
\caption{{Business question: Which brands are most visible in social-post supply? The evidence captures Instagram and TikTok posting across BHOB and competitors.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{social_content_category_distribution.png}}
\caption{{Business question: What content categories are supplied to the market? General wellness, skin/body care, promotion/conversion, ingredient benefits, and sustainability appear as major content areas.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{social_content_category_by_brand_heatmap.png}}
\caption{{Business question: How do competitors differ in content category mix? This shows communication supply, not direct customer demand.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{social_strategic_purpose_by_brand.png}}
\caption{{Business question: Are brands using social for education, awareness, conversion, or trust-building? Strategic purpose differs by brand.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{social_trust_signal_used_by_brand.png}}
\caption{{Business question: Which trust cues are used in brand communication? Product knowledge, demonstrations, ingredient/safety cues, sustainability, and commercial offers appear across brands.}}
\end{{figure}}

\subsection{{Interpreting Social Reaction Metrics}}
Instagram post-level engagement metrics were not visible in the canonical evidence, so Instagram content is analyzed by content supply, format, category, trust cues, and comment evidence rather than engagement ranking. TikTok views are available for a subset of rows, and are used as visibility/attention indicators only.

High TikTok views should not be interpreted as purchase intent, conversion, product preference, or brand superiority. In particular, The Body Shop Indonesia's high TikTok visibility and promotion-heavy content may reflect brand scale, account maturity, paid or algorithmic distribution, campaign timing, retail footprint, and broader awareness. The transferable lesson for BHOB is not noisy discount urgency. It is clearer hook structure, product proof, use-case translation, and credible trust cues in short-form formats.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{tiktok_views_distribution.png}}
\caption{{Business question: What is the distribution of available TikTok views? Views are attention signals, not conversion or purchase proof.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{top_tiktok_posts_by_views.png}}
\caption{{Business question: Which TikTok posts received the most visible views? This identifies high-visibility content, not confirmed preference or conversion.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.88\linewidth]{{tiktok_views_by_content_category.png}}
\caption{{Business question: Which TikTok content categories are associated with higher median views where views are available?}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.88\linewidth]{{tiktok_views_by_brand.png}}
\caption{{Business question: Which brands show higher median TikTok views in the sampled evidence? This is visibility, not conversion.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.88\linewidth]{{tiktok_views_by_strategic_purpose.png}}
\caption{{Business question: Which strategic purposes appear more visible on TikTok? Interpret as attention patterns only.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.88\linewidth]{{tiktok_views_by_post_type.png}}
\caption{{Business question: Which post types appear more visible on TikTok where view data exists?}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{social_comment_theme_distribution.png}}
\caption{{Business question: What do visible social comments indicate? Social comments are mostly reaction and information-seeking evidence.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{social_comment_theme_by_platform.png}}
\caption{{Business question: How do comment themes differ between Instagram and TikTok? Both are more discovery/reaction-oriented than marketplace reviews.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.88\linewidth]{{captured_comments_by_content_category.png}}
\caption{{Business question: Which content categories generated captured visible social comments? This chart uses captured comments only, not unavailable Instagram engagement metrics.}}
\end{{figure}}

\subsection{{Content Reaction Summary}}
The table below keeps the content reaction matrix readable by separating post supply, available TikTok view rows, median TikTok visibility, and captured visible comments.

{latex_table_from_df(content_reaction_report_df, widths=[0.20, 0.07, 0.13, 0.13, 0.12, 0.29])}

\subsection{{Top TikTok Posts by Available Views}}
{latex_table_from_df(top_tiktok_table.head(10), widths=[0.15, 0.08, 0.14, 0.14, 0.11, 0.32]) if tiktok_view_analysis_possible else 'TikTok view analysis was not available because no valid view metrics were present.'}

Transferable competitor content behaviors for BHOB include calm product demos, ingredient/use-case education, sensitive-skin reassurance, review proof surfacing, and sourcing/certification storytelling. Less transferable behaviors include noisy discount urgency, generic retail-campaign mimicry, unsupported health claims, and trend-chasing that weakens BHOB's Bali-rooted herbal specificity.

\section{{Platform Role Analysis}}
Each platform performs a different job in the customer journey. Collapsing them into one channel view would overstate social engagement and understate marketplace proof.

{latex_table_from_df(platform_role_report_df, widths=[0.11, 0.27, 0.18, 0.29, 0.09])}

For BHOB, the platform implication is structural. Instagram can clarify brand image and soft trust. TikTok can create discovery and quick proof-framing. Tokopedia and Shopee must carry validation, proof-density, and operational reassurance. The website should operate as a credibility anchor, but direct website behavior was not measured in the canonical CSVs.

\section{{Competitor Benchmark Learning}}
Competitor evidence is not used to copy competitors wholesale. It is used to understand which proof systems the market already rewards or expects.

\subsection{{Borrow / Avoid for BHOB}}
{latex_table_from_df(borrow_avoid_df, widths=[0.15, 0.33, 0.33, 0.11])}

The strongest competitor learning is that digital trust is built by visible systems: review volume, product/category clarity, ingredient and safety proof, operational reassurance, and content that makes use cases obvious. BHOB should adapt these systems through its own authentic assets rather than copying retail-campaign noise.

\section{{BHOB Market Gap Assessment}}
The market gap assessment focuses on public digital evidence gaps, not product quality judgments. Low review visibility is a proof-density gap: customers have less public evidence to validate BHOB online.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{bhob_gap_severity_chart.png}}
\caption{{Business question: Which BHOB market gaps are most severe before STP and strategy? Review density, marketplace proof, customer comment density, and offline-to-online credibility transfer are central gaps.}}
\end{{figure}}

{latex_table_from_df(gap_main_df, widths=[0.20, 0.09, 0.10, 0.52])}

The evidence points toward a market readiness issue: BHOB has credible offline and authenticity assets, but the sampled public digital environment does not yet make those assets sufficiently visible as marketplace proof. This should be validated and addressed before final positioning or campaign strategy is built.

\section{{Marketing Information Needs}}
This section converts the report into a monitoring framework. It is practical, but it is not an implementation roadmap. The goal is to identify what BHOB should track so future STP, positioning, content, marketplace, and strategy decisions are evidence-led.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{marketing_information_needs_priority_ranked.png}}
\caption{{Business question: Which information needs are highest priority, and how much collection effort do they require? Bars show priority, color shows confidence, and labels show priority/effort/confidence.}}
\end{{figure}}

{latex_table_from_df(info_needs_main_df, widths=[0.21, 0.13, 0.13, 0.07, 0.07, 0.31])}

The highest-priority information needs are those tied to proof-density and friction: review volume, review themes, packaging/shipping complaints, sensitive-skin questions, where-to-buy questions, and product-page proof completeness. These metrics support future STP, marketplace improvement, content pillar development, and social-to-marketplace conversion design.

\section{{Implications for STP and Next Phases}}
This report prepares the ground for STP and later strategy in five ways.

\begin{{enumerate}}[leftmargin=*]
\item \textbf{{Segmentation preparation.}} Needs/wants can inform segment hypotheses around proof-seeking buyers, suitability-focused buyers, sensory/ritual buyers, value evaluators, and discovery-stage browsers without turning them into final segments yet.
\item \textbf{{Targeting preparation.}} Platform roles indicate where future targets may need to be reached differently: social for discovery and education, marketplace for validation and proof.
\item \textbf{{Positioning preparation.}} BHOB's potential positioning should be tested against proof requirements: authenticity, safety, ingredient credibility, sensory experience, repeat usefulness, and operational reliability.
\item \textbf{{Content pillar preparation.}} Content should be built around market information needs: usage guidance, ingredient/certification proof, sensory translation, sourcing proof, review proof, and purchase-path clarity.
\item \textbf{{Marketplace improvement preparation.}} Review generation, PDP proof completeness, original-product assurance, shipping/packaging reassurance, and seller responsiveness should be treated as future strategic inputs.
\end{{enumerate}}

The report does not create the final digital marketing strategy. It defines the market requirements that strategy should respect.

\section{{Confidence and Limitations}}
This report is based on qualitative public digital observation plus structured coding. It is not a statistically representative survey and should not be read as the full Indonesian market.

Key limitations:
\begin{{itemize}}[leftmargin=*]
\item Competitor marketplace evidence is much stronger than BHOB-specific customer evidence.
\item BHOB-specific customer-language evidence is sparse and must remain low-sample.
\item Marketplace metadata is context only and not individual customer-language evidence.
\item Instagram post-level likes, views, comments, shares, and saves were not visible in the canonical evidence.
\item TikTok views are available for visibility analysis, but likes/shares/saves are not available for post-level ranking.
\item Views should not be interpreted as conversion, purchase intent, or preference by themselves.
\item Some Tokopedia review snippets are truncated.
\item The needs/wants map is an analytical synthesis, not a statistically validated market model.
\end{{itemize}}

The main interpretive safeguard is confidence tagging. High-confidence findings are repeated across many rows and/or strong evidence streams. Medium-confidence findings are directional. Low-confidence findings are used only as hypotheses to validate.

\section{{Appendix}}
\subsection{{Detailed Needs/Wants Matrix}}
\textbf{{Table 14.1A -- Need and Evidence}}

{latex_table_from_df(need_matrix_evidence_df, widths=[0.15, 0.25, 0.09, 0.13, 0.11, 0.11, 0.09], landscape=True, font=r"\footnotesize")}

\textbf{{Table 14.1B -- Trust, Barrier, and Content Mapping}}

{latex_table_from_df(need_matrix_mapping_df, widths=[0.18, 0.20, 0.19, 0.18, 0.21], landscape=True, font=r"\footnotesize")}

\textbf{{Table 14.1C -- BHOB Implication}}

{latex_table_from_df(need_matrix_implication_df, widths=[0.17, 0.38, 0.32, 0.08], landscape=True, font=r"\footnotesize")}

\subsection{{Trust Signal Framework Table}}
{latex_table_from_df(trust_framework_appendix_df, widths=[0.18, 0.22, 0.09, 0.21, 0.16, 0.09], landscape=True, font=r"\footnotesize")}

\subsection{{Purchase Barrier Table}}
{latex_table_from_df(barrier_appendix_df, widths=[0.16, 0.24, 0.09, 0.15, 0.22, 0.09], landscape=True, font=r"\footnotesize")}

\subsection{{Platform Role Matrix}}
\textbf{{Role and evidence}}

{latex_table_from_df(platform_role_evidence_df, widths=[0.12, 0.29, 0.23, 0.21, 0.09], landscape=True, font=r"\footnotesize")}

\textbf{{Limitations and implications}}

{latex_table_from_df(platform_role_caveat_df, widths=[0.14, 0.35, 0.36, 0.09], landscape=True, font=r"\footnotesize")}

\subsection{{Competitor Benchmark Learning Matrix}}
{latex_table_from_df(competitor_learning_appendix_df, widths=[0.18, 0.34, 0.34, 0.09], landscape=True, font=r"\footnotesize")}

\subsection{{BHOB Gap Matrix}}
{latex_table_from_df(gap_appendix_df, widths=[0.15, 0.21, 0.13, 0.20, 0.07, 0.09, 0.10], landscape=True, font=r"\footnotesize")}

\subsection{{Marketing Information Needs Table}}
{latex_table_from_df(info_needs_appendix_df, widths=[0.19, 0.13, 0.13, 0.27, 0.07, 0.07, 0.09], landscape=True, font=r"\footnotesize")}

\subsection{{Data Dictionary Summary}}
\begin{{longtable}}{{p{{0.28\linewidth}}p{{0.64\linewidth}}}}
\toprule
Field family & Use in this report \\
\midrule
\endfirsthead
\toprule
Field family & Use in this report \\
\midrule
\endhead
Record type & Separates social posts, social comments, marketplace reviews, marketplace metadata, and collection targets. \\
Platform and brand & Used for marketplace dynamics, platform roles, competitor learning, and gap analysis. \\
Text and captions & Review/comment text supports customer-language analysis; captions and key messages support brand communication supply analysis. \\
Themes and signals & Themes, trust signals, purchase signals, emotional signals, and complaint types are used to build needs/wants, barriers, and trust frameworks. \\
Engagement metrics & TikTok views are used where available; Instagram engagement metrics are unavailable in canonical evidence. \\
Marketplace metadata & Used only as proof-density context for rating, sold volume, and review-count comparison. \\
\bottomrule
\end{{longtable}}

\subsection{{Chart List}}
{latex_table_from_df(chart_list_df, widths=[0.08, 0.34, 0.32, 0.20], font=r"\footnotesize")}

\end{{document}}
"""
TEX_PATH.write_text(tex, encoding="utf-8")

print(json.dumps({
    "social_rows": len(social),
    "comments_rows": len(comments),
    "real_social_posts": len(social_real),
    "marketplace_reviews": len(marketplace),
    "social_comments": len(social_comments),
    "metadata_rows": len(metadata),
    "collection_target_rows": len(social_targets) + len(comment_targets),
    "figures_generated": len([v for v in figures.values() if v]),
    "needs_matrix_rows": len(needs_matrix_df),
    "platform_role_rows": len(platform_role_df),
    "gap_rows": len(gap_df),
    "content_reaction_rows": len(content_reaction_summary),
    "tiktok_view_rows": int(tiktok_view_valid.shape[0]) if tiktok_view_analysis_possible else 0,
    "latex": str(TEX_PATH),
}, indent=2))
'''


nb = nbf.v4.new_notebook()
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "pygments_lexer": "ipython3"},
}
nb["cells"] = [
    nbf.v4.new_markdown_cell("# BHOB Marketplace and Customer Needs/Wants Mapping Analysis\n\nThis notebook loads the canonical CSV datasets, performs aggregate marketplace/customer-needs analysis, generates figures and supporting matrices, writes the methodology appendix, and writes the LaTeX report source. It does not collect new data and does not revise Report 1."),
    nbf.v4.new_markdown_cell("## Analysis Pipeline\n\nThe code below is intentionally self-contained so Report 2 can be reproduced from canonical repository evidence."),
    nbf.v4.new_code_cell(analysis_code),
]

NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
nbf.write(nb, NOTEBOOK_PATH)
print(NOTEBOOK_PATH)
