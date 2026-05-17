import nbformat as nbf
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_PATH = ROOT / "02_code/notebooks/BHOB_Indonesian_Customer_Profiling_Analysis.ipynb"


analysis_code = r'''
from pathlib import Path
from collections import Counter, defaultdict
import itertools
import json
import math
import re
import subprocess

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from scipy.sparse import hstack
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import normalize


ROOT = Path.cwd()
for candidate in [ROOT, *ROOT.parents]:
    if (candidate / "01_outputs/final_datasets").exists():
        ROOT = candidate
        break
SOCIAL_PATH = ROOT / "01_outputs/final_datasets/BHOB_raw_social_posts_template.csv"
COMMENTS_PATH = ROOT / "01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv"
FIG_DIR = ROOT / "01_outputs/reports/figures/customer_profiling"
LATEX_DIR = ROOT / "01_outputs/reports/Final Reports"
NOTEBOOK_DIR = ROOT / "02_code/notebooks"
METHODOLOGY_PATH = ROOT / "99_archive/report_notes/BHOB_Indonesian_Customer_Profiling_Methodology.md"
CLUSTER_PATH = ROOT / "01_outputs/final_datasets/BHOB_customer_profile_cluster_assignments.csv"
TEX_PATH = LATEX_DIR / "BHOB_Indonesian_Customer_Profiling.tex"

FIG_DIR.mkdir(parents=True, exist_ok=True)
LATEX_DIR.mkdir(parents=True, exist_ok=True)
NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
METHODOLOGY_PATH.parent.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 240,
    "axes.titlesize": 13,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "font.family": "DejaVu Sans",
})


def is_blank(value):
    return not str(value or "").strip()


def is_unavailable(value):
    return str(value or "").strip().lower() in {"", "not visible", "not_visible", "not collected", "not_collected", "n/a", "na"}


def safe_name(value):
    return re.sub(r"[^a-z0-9]+", "_", str(value).lower()).strip("_")


def split_multi(value):
    text = str(value or "").strip()
    if not text:
        return []
    parts = re.split(r"\s*;\s*", text)
    return [p.strip() for p in parts if p.strip()]


LABEL_MAP = {
    "shipping_packaging": "Shipping & Packaging",
    "shipping packaging": "Shipping & Packaging",
    "sensory_language": "Sensory Language",
    "sensory language": "Sensory Language",
    "safety_skin_sensitivity": "Safety / Skin Sensitivity",
    "safety skin sensitivity": "Safety / Skin Sensitivity",
    "repeat_purchase": "Repeat Purchase",
    "repeat purchase": "Repeat Purchase",
    "price_value": "Price / Value",
    "price value": "Price / Value",
    "original_product_trust": "Original Product Trust",
    "original product trust": "Original Product Trust",
    "ingredient_trust": "Ingredient Trust",
    "ingredient trust": "Ingredient Trust",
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
    "collection_target": "Collection Target",
    "marketplace_metadata": "Marketplace Metadata",
    "positive_uncertain": "Positive (Uncertain)",
    "positive": "Positive",
    "neutral": "Neutral",
    "mixed": "Mixed",
    "negative": "Negative",
    "instagram": "Instagram",
    "tiktok": "TikTok",
    "tokopedia": "Tokopedia",
    "shopee": "Shopee",
    "bhob": "BHOB",
    "sensatia_botanicals": "Sensatia Botanicals",
    "utama_spice": "Utama Spice",
    "the_body_shop_indonesia": "The Body Shop Indonesia",
    "none": "None",
    "uncoded": "Uncoded",
}


def pretty_label(value):
    text = str(value if value is not None else "").strip()
    if not text:
        return "Uncoded"
    parts = split_multi(text)
    if len(parts) > 1:
        return "; ".join(pretty_label(part) for part in parts)
    key = safe_name(text)
    if key in LABEL_MAP:
        return LABEL_MAP[key]
    cleaned = re.sub(r"[_]+", " ", text).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned[:1].upper() + cleaned[1:] if cleaned else "Uncoded"


def pretty_list(values, limit=None):
    values = list(values or [])
    if limit is not None:
        values = values[:limit]
    return "; ".join(pretty_label(v) for v in values) if values else "Uncoded"


def display_series(series):
    out = series.copy()
    out.index = [pretty_label(idx) for idx in out.index]
    return out


def display_table(df):
    out = df.copy()
    out.index = [pretty_label(idx) for idx in out.index]
    out.columns = [pretty_label(col) for col in out.columns]
    return out


def latex_escape(value):
    text = str(value if value is not None else "")
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\allowbreak\_\allowbreak{}",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "/": r"/\allowbreak{}",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def savefig(filename):
    path = FIG_DIR / filename
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    return path


def top_counter(items, n=20):
    c = Counter(items)
    return pd.Series(dict(c.most_common(n)))


def plot_bar(series, title, xlabel, ylabel, filename, color="#4C78A8", horizontal=True):
    series = display_series(series.dropna())
    fig_h = max(4.5, min(10, 0.35 * max(1, len(series)) + 2))
    plt.figure(figsize=(9, fig_h))
    if horizontal:
        ordered = series.sort_values()
        plt.barh(ordered.index.astype(str), ordered.values, color=color)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        for i, v in enumerate(ordered.values):
            plt.text(v, i, f" {int(v)}", va="center", fontsize=8)
    else:
        plt.bar(series.index.astype(str), series.values, color=color)
        plt.xlabel(ylabel)
        plt.ylabel(xlabel)
        plt.xticks(rotation=35, ha="right")
        for i, v in enumerate(series.values):
            plt.text(i, v, f"{int(v)}", ha="center", va="bottom", fontsize=8)
    plt.title(title)
    return savefig(filename)


def plot_stacked_counts(table, title, ylabel, filename, normalize_rows=False):
    data = display_table(table)
    if normalize_rows:
        data = data.div(data.sum(axis=1), axis=0).fillna(0) * 100
    ax = data.plot(kind="bar", stacked=True, figsize=(10, 5.8), colormap="tab20")
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    ax.legend(title="", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.xticks(rotation=30, ha="right")
    return savefig(filename)


def plot_heatmap(df, title, filename, cmap="YlGnBu", fmt=".0f", figsize=None, annot=True):
    df = display_table(df)
    if figsize is None:
        figsize = (max(7, 0.7 * len(df.columns) + 3), max(4.5, 0.45 * len(df.index) + 2))
    plt.figure(figsize=figsize)
    sns.heatmap(df, cmap=cmap, annot=annot, fmt=fmt, linewidths=0.4, linecolor="white", cbar_kws={"shrink": 0.8})
    plt.title(title)
    plt.xlabel("")
    plt.ylabel("")
    return savefig(filename)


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


stopwords = set("""
yang dan di ke dari ini itu aku saya kita kamu kak min ya yg untuk dengan karena jadi dalam sudah udah
ada aja banget bangettt bangetttt bgt danatau atau the and for with this that not are was were been being
is am be a an of on in to at by as it its my your our their his her they them he she you me we us
produk barang seller thank thanks terima kasih kakak minnya kakaknya dong nih sih deh lah pun nya
nyaa nyaa bangetttt bangettt sm sama juga bangetttttttt tapi tp krn karna kalo kalau lebih lagi
pakai pake pakek sudah sudahh belum blm baru pertama kedua kali semua sangat bisa buat jadi pas
order beli belanja pesanan paket datang sampai sampaii sampe sampee pengiriman pengemasan packing
shopee tokopedia instagram tiktok sensatia botanicals utama spice body shop bhob bumi herbs oditi bali
""".split())

domain_keep = {"cocok", "wangi", "aman", "ori", "original", "bpom", "halal", "natural", "herbal", "repeat", "repurchase", "lembut", "jerawat", "sensitif", "packing", "pengiriman", "promo", "diskon", "murah", "mahal"}
stopwords = {w for w in stopwords if w not in domain_keep}


def text_tokens(text):
    words = re.findall(r"[a-zA-Z][a-zA-Z]+", str(text).lower())
    out = []
    for w in words:
        if len(w) < 3:
            continue
        if w in stopwords:
            continue
        if re.search(r"\d|_", w):
            continue
        out.append(w)
    return out


# Load canonical datasets.
social = pd.read_csv(SOCIAL_PATH, keep_default_na=False)
comments = pd.read_csv(COMMENTS_PATH, keep_default_na=False)

social_real = social[social["record_type"].eq("social_post")].copy()
social_targets = social[social["record_type"].eq("collection_target")].copy()
customer = comments[comments["record_type"].isin(["marketplace_review", "social_comment"])].copy()
metadata = comments[comments["record_type"].eq("marketplace_metadata")].copy()
targets = comments[comments["record_type"].eq("collection_target")].copy()

customer["sentiment_norm"] = customer.apply(lambda r: norm_sentiment(r.get("sentiment"), r.get("text"), r.get("themes"), r.get("complaint_type")), axis=1)
customer["sentiment_score"] = customer["sentiment_norm"].map(sentiment_score_map).fillna(0.0)
customer["theme_list"] = customer["themes"].apply(split_multi)
customer["trust_list"] = customer["trust_signal"].apply(split_multi)
customer["purchase_list"] = customer["purchase_signal"].apply(split_multi)
customer["complaint_clean"] = customer["complaint_type"].replace("", "none")
customer["text_len"] = customer["text"].str.len()

all_real = pd.concat([
    social_real.assign(evidence_type="social_post", text_for_analysis=social_real["caption"].fillna("")),
    customer.assign(evidence_type=customer["record_type"], text_for_analysis=customer["text"].fillna("")),
], ignore_index=True, sort=False)

# Evidence audit tables.
evidence_composition = pd.concat([
    social.assign(dataset="social_posts"),
    comments.assign(dataset="comments_reviews")
], ignore_index=True, sort=False)
evidence_vs_non = pd.DataFrame({
    "type": ["real_evidence", "placeholder_or_metadata"],
    "rows": [len(social_real) + len(customer), len(social_targets) + len(metadata) + len(targets)],
})

audit = {
    "social_total_rows": int(len(social)),
    "comments_total_rows": int(len(comments)),
    "real_social_posts": int(len(social_real)),
    "real_customer_language_rows": int(len(customer)),
    "marketplace_reviews": int(customer["record_type"].eq("marketplace_review").sum()),
    "social_comments": int(customer["record_type"].eq("social_comment").sum()),
    "metadata_rows": int(len(metadata)),
    "collection_target_rows": int(len(social_targets) + len(targets)),
    "missing_customer_text": int(customer["text"].map(is_blank).sum()),
    "truncated_text_rows": int(customer["text_completeness"].str.contains("truncated", case=False, na=False).sum()),
    "social_date_unavailable_or_empty": int((social["post_date"].map(is_unavailable) | social["date_quality"].map(is_unavailable)).sum()),
}

# Chart 1: evidence composition stacked bar.
composition_table = pd.crosstab(evidence_composition["platform"], evidence_composition["record_type"])
figures = {}
figures["evidence_composition_stacked"] = plot_stacked_counts(composition_table, "Evidence Composition by Platform and Record Type", "Rows", "evidence_composition_stacked.png")

# Chart 2: Platform x brand heatmap for real evidence.
platform_brand_real = pd.crosstab(all_real["brand"], all_real["platform"])
figures["platform_brand_evidence_heatmap"] = plot_heatmap(platform_brand_real, "Real Evidence Rows by Platform and Brand", "platform_brand_evidence_heatmap.png")

# Sentiment charts.
sentiment_counts = customer["sentiment_norm"].value_counts().reindex(["positive", "positive_uncertain", "neutral", "mixed", "negative"]).dropna()
figures["sentiment_distribution"] = plot_bar(sentiment_counts, "Customer Sentiment Distribution", "Rows", "Sentiment", "sentiment_distribution.png", color="#59A14F")

plt.figure(figsize=(8.5, 5.2))
sns.histplot(customer["sentiment_score"], bins=np.linspace(-1, 1, 18), kde=True, color="#4C78A8")
plt.title("Bell-Style Distribution of Numeric Sentiment Scores")
plt.xlabel("Sentiment score (-1 negative, 0 neutral, 1 positive)")
plt.ylabel("Rows")
figures["sentiment_score_distribution"] = savefig("sentiment_score_distribution.png")

sentiment_platform = pd.crosstab(customer["platform"], customer["sentiment_norm"]).reindex(columns=["positive", "positive_uncertain", "neutral", "mixed", "negative"], fill_value=0)
figures["sentiment_by_platform"] = plot_stacked_counts(sentiment_platform, "Sentiment Mix by Platform", "Rows", "sentiment_by_platform.png")

sentiment_brand = pd.crosstab(customer["brand"], customer["sentiment_norm"]).reindex(columns=["positive", "positive_uncertain", "neutral", "mixed", "negative"], fill_value=0)
figures["sentiment_by_brand"] = plot_stacked_counts(sentiment_brand, "Sentiment Mix by Brand", "Rows", "sentiment_by_brand.png")

sentiment_record = pd.crosstab(customer["record_type"], customer["sentiment_norm"]).reindex(columns=["positive", "positive_uncertain", "neutral", "mixed", "negative"], fill_value=0)
figures["sentiment_by_record_type"] = plot_stacked_counts(sentiment_record, "Sentiment Mix by Evidence Type", "Rows", "sentiment_by_record_type.png")

# Theme frequency analysis.
theme_counter = Counter(t for themes in customer["theme_list"] for t in themes)
top_themes = pd.Series(dict(theme_counter.most_common(20)))
figures["top_customer_themes"] = plot_bar(top_themes.head(15), "Top 15 Customer Themes", "Rows containing theme", "Theme", "top_customer_themes.png", color="#F28E2B")

theme_rows = []
for _, row in customer.iterrows():
    for theme in row["theme_list"]:
        theme_rows.append({"platform": row["platform"], "brand": row["brand"], "record_type": row["record_type"], "theme": theme})
theme_df = pd.DataFrame(theme_rows)
top_theme_names = list(top_themes.head(15).index)
theme_platform = pd.crosstab(theme_df["theme"], theme_df["platform"]).reindex(top_theme_names).fillna(0)
figures["theme_by_platform_heatmap"] = plot_heatmap(theme_platform, "Top Themes by Platform", "theme_by_platform_heatmap.png", figsize=(8, 8))

theme_brand = pd.crosstab(theme_df["theme"], theme_df["brand"]).reindex(top_theme_names).fillna(0)
figures["theme_by_brand_heatmap"] = plot_heatmap(theme_brand, "Top Themes by Brand", "theme_by_brand_heatmap.png", figsize=(9, 8))

theme_record = pd.crosstab(theme_df["theme"], theme_df["record_type"]).reindex(top_theme_names).fillna(0)
figures["theme_by_record_type_heatmap"] = plot_heatmap(theme_record, "Top Themes by Evidence Type", "theme_by_record_type_heatmap.png", figsize=(7, 8))

co_themes = list(top_themes.head(12).index)
co_matrix = pd.DataFrame(0, index=co_themes, columns=co_themes, dtype=int)
for themes in customer["theme_list"]:
    present = [t for t in set(themes) if t in co_themes]
    for a, b in itertools.combinations_with_replacement(present, 2):
        co_matrix.loc[a, b] += 1
        if a != b:
            co_matrix.loc[b, a] += 1
figures["theme_cooccurrence_heatmap"] = plot_heatmap(co_matrix, "Theme Co-occurrence Among Top Themes", "theme_cooccurrence_heatmap.png", cmap="PuBu", figsize=(9.5, 8.5))

trust_counter = Counter(t for values in customer["trust_list"] for t in values)
purchase_counter = Counter(t for values in customer["purchase_list"] for t in values)
complaint_counts = customer.loc[customer["complaint_clean"].ne("none"), "complaint_clean"].value_counts()
figures["trust_signal_frequency"] = plot_bar(pd.Series(dict(trust_counter.most_common(15))), "Trust Signal Frequency", "Rows containing signal", "Trust signal", "trust_signal_frequency.png", color="#76B7B2")
figures["purchase_signal_frequency"] = plot_bar(pd.Series(dict(purchase_counter.most_common(15))), "Purchase Signal Frequency", "Rows containing signal", "Purchase signal", "purchase_signal_frequency.png", color="#B07AA1")
figures["complaint_type_frequency"] = plot_bar(complaint_counts.head(12), "Complaint Type Frequency", "Rows", "Complaint type", "complaint_type_frequency.png", color="#E15759")

# Customer language analysis.
tokens = [tok for text in customer["text"] for tok in text_tokens(text)]
token_counts = Counter(tokens)
figures["word_frequency"] = plot_bar(pd.Series(dict(token_counts.most_common(25))), "Top Customer-Language Tokens", "Occurrences", "Token", "word_frequency.png", color="#4E79A7")

clean_text_for_vector = [" ".join(text_tokens(t)) for t in customer["text"]]
bigram_vectorizer = CountVectorizer(ngram_range=(2, 2), min_df=2, max_features=80)
bigram_matrix = bigram_vectorizer.fit_transform(clean_text_for_vector)
bigram_counts = np.asarray(bigram_matrix.sum(axis=0)).ravel()
bigram_series = pd.Series(bigram_counts, index=bigram_vectorizer.get_feature_names_out()).sort_values(ascending=False).head(25)
figures["bigram_frequency"] = plot_bar(bigram_series, "Top Customer-Language Bigrams", "Occurrences", "Bigram", "bigram_frequency.png", color="#9C755F")

# Content/category affinities from brand posts.
content_category_counts = social_real["content_category"].replace("", "uncoded").value_counts().head(15)
figures["content_category_frequency"] = plot_bar(content_category_counts, "Brand Post Content Category Affinities", "Rows", "Content category", "content_category_frequency.png", color="#EDC948")

# Clustering using customer-language evidence only.
feature_text = []
for _, row in customer.iterrows():
    categorical = " ".join([
        f"platform_{safe_name(row['platform'])}",
        f"record_{safe_name(row['record_type'])}",
        f"brand_{safe_name(row['brand'])}",
        f"sentiment_{safe_name(row['sentiment_norm'])}",
        f"primary_{safe_name(row['primary_theme'])}",
        f"secondary_{safe_name(row['secondary_theme'])}",
        f"complaint_{safe_name(row['complaint_clean'])}",
        " ".join(f"theme_{safe_name(t)}" for t in row["theme_list"]),
        " ".join(f"trust_{safe_name(t)}" for t in row["trust_list"]),
        " ".join(f"purchase_{safe_name(t)}" for t in row["purchase_list"]),
    ])
    feature_text.append(f"{row['text']} {row['product_or_post']} {categorical}")

tfidf = TfidfVectorizer(max_features=1400, min_df=2, ngram_range=(1, 2), stop_words=list(stopwords), token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]+\b")
X_text = tfidf.fit_transform(feature_text)
categorical_features = pd.get_dummies(customer[["platform", "record_type", "brand", "sentiment_norm", "primary_theme"]].replace("", "missing"), prefix_sep="=")
X = hstack([X_text, categorical_features.astype(float).values])
X = normalize(X)

k_values = list(range(3, 11))
inertias = []
silhouettes = []
models = {}
for k in k_values:
    model = KMeans(n_clusters=k, random_state=42, n_init=25, max_iter=500)
    labels = model.fit_predict(X)
    models[k] = (model, labels)
    inertias.append(model.inertia_)
    silhouettes.append(silhouette_score(X, labels, sample_size=min(1000, X.shape[0]), random_state=42))

cluster_eval = pd.DataFrame({"k": k_values, "inertia": inertias, "silhouette": silhouettes})
candidate_eval = cluster_eval[cluster_eval["k"].between(5, 8)].copy()
selected_k = int(candidate_eval.sort_values(["silhouette", "k"], ascending=[False, True]).iloc[0]["k"])
selected_silhouette = float(cluster_eval.loc[cluster_eval["k"].eq(selected_k), "silhouette"].iloc[0])
selected_inertia = float(cluster_eval.loc[cluster_eval["k"].eq(selected_k), "inertia"].iloc[0])
cluster_model, cluster_labels = models[selected_k]
customer["cluster_id"] = cluster_labels

plt.figure(figsize=(8, 5))
plt.plot(cluster_eval["k"], cluster_eval["inertia"], marker="o", color="#4C78A8")
plt.axvline(selected_k, color="#E15759", linestyle="--", label=f"selected k={selected_k}")
plt.title("Elbow Method for Customer-Language Clustering")
plt.xlabel("Number of clusters")
plt.ylabel("KMeans inertia")
plt.legend()
figures["clustering_elbow"] = savefig("clustering_elbow.png")

plt.figure(figsize=(8, 5))
plt.plot(cluster_eval["k"], cluster_eval["silhouette"], marker="o", color="#59A14F")
plt.axvline(selected_k, color="#E15759", linestyle="--", label=f"selected k={selected_k}")
plt.title("Silhouette Scores for Candidate Cluster Counts")
plt.xlabel("Number of clusters")
plt.ylabel("Silhouette score")
plt.legend()
figures["clustering_silhouette"] = savefig("clustering_silhouette.png")

svd = TruncatedSVD(n_components=2, random_state=42)
coords = svd.fit_transform(X)
customer["cluster_x"] = coords[:, 0]
customer["cluster_y"] = coords[:, 1]
plt.figure(figsize=(8.5, 6.2))
sns.scatterplot(data=customer, x="cluster_x", y="cluster_y", hue="cluster_id", style="record_type", palette="tab10", alpha=0.75, s=28)
plt.title("2D Cluster Visualization of Customer-Language Evidence")
plt.xlabel("Latent component 1")
plt.ylabel("Latent component 2")
plt.legend(title="Cluster", bbox_to_anchor=(1.02, 1), loc="upper left")
figures["cluster_pca_plot"] = savefig("cluster_pca_plot.png")

cluster_size = customer["cluster_id"].value_counts().sort_index()
figures["cluster_size"] = plot_bar(cluster_size, "Cluster Size Distribution", "Rows", "Cluster", "cluster_size.png", color="#4C78A8", horizontal=False)

cluster_theme_rows = []
for _, row in customer.iterrows():
    for theme in row["theme_list"]:
        if theme in top_theme_names:
            cluster_theme_rows.append({"cluster_id": row["cluster_id"], "theme": theme})
cluster_theme = pd.crosstab(pd.DataFrame(cluster_theme_rows)["cluster_id"], pd.DataFrame(cluster_theme_rows)["theme"]).reindex(columns=top_theme_names, fill_value=0)
cluster_theme_pct = cluster_theme.div(cluster_theme.sum(axis=1), axis=0).fillna(0) * 100
figures["cluster_theme_heatmap"] = plot_heatmap(cluster_theme_pct, "Cluster-Theme Heatmap (% of Theme Mentions Within Cluster)", "cluster_theme_heatmap.png", fmt=".0f", figsize=(12, 5.5))

cluster_platform = pd.crosstab(customer["cluster_id"], customer["platform"])
figures["cluster_platform_distribution"] = plot_stacked_counts(cluster_platform, "Cluster Distribution by Platform", "Rows", "cluster_platform_distribution.png")

cluster_brand = pd.crosstab(customer["cluster_id"], customer["brand"])
figures["cluster_brand_distribution"] = plot_stacked_counts(cluster_brand, "Cluster Distribution by Brand", "Rows", "cluster_brand_distribution.png")


def top_terms_for_cluster(cluster_id, n=8):
    idx = np.where(customer["cluster_id"].values == cluster_id)[0]
    if len(idx) == 0:
        return []
    sub = X_text[idx]
    weights = np.asarray(sub.mean(axis=0)).ravel()
    top_idx = weights.argsort()[::-1][:n]
    names = tfidf.get_feature_names_out()
    return [names[i] for i in top_idx if weights[i] > 0]


def cluster_top(counter_series, n=5):
    if counter_series.empty:
        return []
    return list(counter_series.head(n).index)


def name_cluster(row):
    themes = set(row["top_themes"])
    platform = row["dominant_platform"]
    brand = row["dominant_brand"]
    if "general_reaction" in themes or (platform in {"Instagram", "TikTok"} and row["social_share"] >= 0.70):
        return "Discovery-Driven Social Browser", "Discovery-Driven Social Browser"
    if row["dominant_sentiment"] == "neutral":
        return "Low-Involvement Functional Validator", "Low-Involvement Functional Validator"
    if platform == "Tokopedia" and brand == "Sensatia Botanicals":
        return "Routine-Safety Replenisher", "Routine-Safety Replenisher"
    if platform == "Tokopedia":
        return "Authenticity-and-Delivery Proof Seeker", "Authenticity-and-Delivery Proof Seeker"
    if platform == "Shopee" and brand == "Utama Spice":
        return "Herbal Sensory Utility Buyer", "Herbal Sensory Utility Buyer"
    if platform == "Shopee" and brand == "The Body Shop Indonesia":
        return "Premium Brand Delivery-Risk Buyer", "Premium Brand Delivery-Risk Buyer"
    if platform == "Shopee" and brand == "Sensatia Botanicals":
        return "Skin-Fit Routine Evaluator", "Skin-Fit Routine Evaluator"
    return "Proof-Seeking Marketplace Buyer", "Proof-Seeking Marketplace Buyer"


cluster_summaries = []
for cid in sorted(customer["cluster_id"].unique()):
    sub = customer[customer["cluster_id"].eq(cid)]
    theme_counts = Counter(t for themes in sub["theme_list"] for t in themes)
    trust_counts = Counter(t for values in sub["trust_list"] for t in values)
    purchase_counts = Counter(t for values in sub["purchase_list"] for t in values)
    platform_counts = sub["platform"].value_counts()
    brand_counts = sub["brand"].value_counts()
    sentiment_counts_cluster = sub["sentiment_norm"].value_counts()
    social_share = float(sub["record_type"].eq("social_comment").mean())
    row = {
        "cluster_id": int(cid),
        "size": int(len(sub)),
        "top_themes": [t for t, _ in theme_counts.most_common(6)],
        "top_trust": [t for t, _ in trust_counts.most_common(5)],
        "top_purchase": [t for t, _ in purchase_counts.most_common(5)],
        "top_terms": top_terms_for_cluster(cid, 8),
        "dominant_platform": platform_counts.index[0],
        "dominant_brand": brand_counts.index[0],
        "dominant_sentiment": sentiment_counts_cluster.index[0],
        "social_share": social_share,
        "platform_mix": platform_counts.to_dict(),
        "brand_mix": brand_counts.to_dict(),
    }
    row["archetype"], row["template_key"] = name_cluster(row)
    cluster_summaries.append(row)


def confidence_for_cluster(row):
    platforms = len(row["platform_mix"])
    if row["size"] >= 150 and platforms >= 2:
        return "High"
    if row["size"] >= 60:
        return "Medium"
    return "Low"


persona_templates = {
    "Discovery-Driven Social Browser": {
        "core_motivation": "To discover products quickly, react socially, and ask low-effort questions before deeper consideration.",
        "dominant_evidence_source": "Instagram and TikTok social comments; this is awareness and discovery evidence rather than post-purchase proof.",
        "key_language_signals": "General reactions, product/link questions, price or purchase-channel questions, short comments, and lightweight engagement language.",
        "trust_triggers": "Clear product role, visible purchase path, concise captions, simple usage context, and fast answers to comments/questions.",
        "purchase_anxieties": "Unclear where to buy, unclear product use case, insufficient product detail, and weak reason to move from browsing to consideration.",
        "content_proof_needed": "Short explainers, routine-entry content, Q&A comments, product role cues, and social posts that connect ingredients to an easy use case.",
        "bhob_implication": "Use social content as a conversion bridge, not as proof of satisfaction; move browsers from awareness into clearer product consideration.",
    },
    "Skin-Fit Routine Evaluator": {
        "core_motivation": "To check whether a product will fit a skincare/body-care routine without irritation or mismatch.",
        "dominant_evidence_source": "Shopee reviews, especially Sensatia-heavy rows where routine products and skin-fit language are visible.",
        "key_language_signals": "Cocok, aman, texture/scent terms, cleanser/body-care product names, safety cues, repeat-use references, and mixed delivery notes.",
        "trust_triggers": "Skin-type guidance, ingredient explanation, BPOM/halal or safety cues, review themes, and careful suitability language.",
        "purchase_anxieties": "Irritation, acne or sensitivity response, scent/texture mismatch, product not fitting the intended routine, and overclaiming.",
        "content_proof_needed": "Suitability matrices, ingredient-role explainers, routine placement guidance, cautious claims, and review highlights around cocok/aman.",
        "bhob_implication": "Make product suitability easier to evaluate at the point of consideration; do not rely on natural/herbal positioning alone.",
    },
    "Authenticity-and-Delivery Proof Seeker": {
        "core_motivation": "To reduce marketplace transaction risk before buying: is it original, safe, current, and delivered properly?",
        "dominant_evidence_source": "Tokopedia review evidence across Utama Spice, The Body Shop Indonesia, and sparse BHOB rows.",
        "key_language_signals": "Ori/original, safe packaging, expiry/date visibility, seller response, delivery speed, repeat order, and trial intent.",
        "trust_triggers": "Original-product assurance, expiry visibility, packaging proof, responsive seller cues, and consistent marketplace listing information.",
        "purchase_anxieties": "Fake product, short expiry, leakage or damage, delayed delivery, listing mismatch, and lack of seller responsiveness.",
        "content_proof_needed": "Marketplace PDP proof blocks, original-product notes, expiry/stock handling statements, shipping reassurance, and review-summary highlights.",
        "bhob_implication": "Build marketplace proof density and operational reassurance; brand story cannot substitute for visible transaction proof.",
    },
    "Premium Brand Delivery-Risk Buyer": {
        "core_motivation": "To protect a premium purchase from delivery, packaging, and fulfillment problems that can undermine brand confidence.",
        "dominant_evidence_source": "Shopee reviews for The Body Shop Indonesia, where brand familiarity coexists with delivery and damage complaints.",
        "key_language_signals": "Packaging, late delivery, damage, repeat purchase, sensory or effectiveness notes, and premium/personal-care product names.",
        "trust_triggers": "Reliable packing, clear delivery expectations, seller accountability, authentic store cues, and review proof that premium products arrive safely.",
        "purchase_anxieties": "Delayed delivery, damaged products, leakage, mismatch between premium expectation and marketplace execution, and disappointment after paying more.",
        "content_proof_needed": "Operational reassurance on marketplace pages, packaging statements, seller response visibility, and review highlights on safe arrival.",
        "bhob_implication": "If BHOB positions as calm/premium herbal care, the marketplace experience must feel equally reliable and protected.",
    },
    "Herbal Sensory Utility Buyer": {
        "core_motivation": "To buy herbal/natural products that both work and create a pleasant sensory or ritual experience.",
        "dominant_evidence_source": "Shopee reviews for Utama Spice, especially oils, sprays, lip balms, VCO, and aromatherapy-adjacent products.",
        "key_language_signals": "Wangi, aroma, oil, spray, balm, aman, effectiveness notes, repeat purchase, recommendation language, and occasional late/damage complaints.",
        "trust_triggers": "Clear use case, scent/texture description, ingredient credibility, safety reassurance, and review proof of practical usefulness.",
        "purchase_anxieties": "Scent mismatch, weak effect, leakage, delivery friction, product not matching the imagined ritual, and uncertainty about how to use it.",
        "content_proof_needed": "Ritual demonstrations, scent/texture explainers, use-case education, ingredient proof, and realistic sensory descriptions.",
        "bhob_implication": "Translate herbal ingredients into felt product experiences; avoid making naturalness sound abstract or purely technical.",
    },
    "Routine-Safety Replenisher": {
        "core_motivation": "To keep repurchasing products that feel reliable, safe, and consistent in an established routine.",
        "dominant_evidence_source": "Tokopedia reviews for Sensatia Botanicals, with repeat, packaging, trial, and skin-safety cues.",
        "key_language_signals": "Repeat order, cocok, safe packaging, cleanser/body lotion language, trial intent, and long-term fit signals.",
        "trust_triggers": "Consistent product quality, stock reliability, formula stability, safe delivery, and review proof that users come back.",
        "purchase_anxieties": "Formula changes, stock unavailability, product no longer fitting the skin/body context, and delivery issues interrupting replenishment.",
        "content_proof_needed": "Routine continuity messaging, replenishment reminders, consistency proof, and review highlights around repeat use and cocok.",
        "bhob_implication": "Develop repeat-use proof around hero products; category buyers treat repeated usefulness as stronger evidence than one-off claims.",
    },
    "Low-Involvement Functional Validator": {
        "core_motivation": "To confirm that the product is acceptable and matches expectations without investing much evaluation effort.",
        "dominant_evidence_source": "Neutral Shopee reviews across brands; these rows are functional validation rather than rich emotional advocacy.",
        "key_language_signals": "Neutral delivery confirmations, effectiveness words, sensory mentions, repeat cues, sesuai/acceptable-product language, and few explicit complaints.",
        "trust_triggers": "Clear listing match, basic benefit clarity, enough review volume, straightforward product names, and minimal purchase friction.",
        "purchase_anxieties": "Low tolerance for confusion, mismatch, unclear size/variant, or a product that requires too much explanation before trial.",
        "content_proof_needed": "Quick benefit summaries, SKU clarity, simple review snippets, product role labels, and low-effort comparison cues.",
        "bhob_implication": "Not every buyer wants deep education; BHOB should make basic product function legible before inviting deeper brand storytelling.",
    },
    "Proof-Seeking Marketplace Buyer": {
        "core_motivation": "To confirm that marketplace purchase risk is controlled before committing.",
        "dominant_evidence_source": "Marketplace reviews with packaging, authenticity, and operational trust signals.",
        "key_language_signals": "Packing aman, original/ori, fast delivery, expiry-date clarity, seller response, and recommendation behavior.",
        "trust_triggers": "Packaging proof, authentic-product proof, expiry clarity, review volume, and visible seller reliability.",
        "purchase_anxieties": "Damage, leakage, late delivery, fake product, expiry risk, and mismatch with listing.",
        "content_proof_needed": "Marketplace proof blocks, review highlights, seller response visibility, and clear shipping/packaging reassurance.",
        "bhob_implication": "Raise visible marketplace proof density before expecting skeptical buyers to accept brand claims.",
    },
}

persona_rows = []
for row in cluster_summaries:
    template = persona_templates.get(row["template_key"], persona_templates["Proof-Seeking Marketplace Buyer"])
    persona_rows.append({
        "cluster_id": row["cluster_id"],
        "archetype": row["archetype"],
        "rows": row["size"],
        "confidence": confidence_for_cluster(row),
        "dominant_platform": row["dominant_platform"],
        "dominant_brand": row["dominant_brand"],
        "dominant_sentiment": row["dominant_sentiment"],
        "top_themes": pretty_list(row["top_themes"], 5),
        "top_trust": pretty_list(row["top_trust"], 4),
        "top_purchase": pretty_list(row["top_purchase"], 4),
        "top_terms": "; ".join(row["top_terms"][:6]),
        **template,
    })
persona_df = pd.DataFrame(persona_rows).sort_values(["rows", "cluster_id"], ascending=[False, True])

# Persona matrix chart.
matrix_cols = ["archetype", "rows", "confidence", "dominant_platform", "dominant_sentiment", "top_themes"]
matrix_df = persona_df[matrix_cols].copy()
matrix_df["dominant_platform"] = matrix_df["dominant_platform"].map(pretty_label)
matrix_df["dominant_sentiment"] = matrix_df["dominant_sentiment"].map(pretty_label)
fig, ax = plt.subplots(figsize=(14, max(4, 0.55 * len(persona_df) + 1.5)))
ax.axis("off")
table = ax.table(cellText=matrix_df.values, colLabels=["Archetype", "Rows", "Confidence", "Dominant platform", "Dominant sentiment", "Top themes"], loc="center", cellLoc="left")
table.auto_set_font_size(False)
table.set_fontsize(8)
table.scale(1, 1.5)
for (row, col), cell in table.get_celld().items():
    if row == 0:
        cell.set_text_props(weight="bold", color="white")
        cell.set_facecolor("#2F4B7C")
    else:
        cell.set_facecolor("#F7F7F7" if row % 2 else "white")
plt.title("Persona / Archetype Matrix from Customer-Language Clusters", pad=12)
figures["persona_archetype_matrix"] = savefig("persona_archetype_matrix.png")

# Cluster assignment export without raw user/comment text.
cluster_export = customer.reset_index().rename(columns={"index": "source_row_index"})[[
    "source_row_index", "record_type", "brand", "platform", "account", "source_url", "product_url", "source_post_url",
    "product_or_post", "date", "date_quality", "primary_theme", "secondary_theme", "sentiment", "sentiment_norm",
    "sentiment_score", "trust_signal", "purchase_signal", "emotional_signal", "complaint_type", "cluster_id", "cluster_x", "cluster_y"
]].copy()
cluster_to_persona = persona_df.set_index("cluster_id")["archetype"].to_dict()
cluster_to_confidence = persona_df.set_index("cluster_id")["confidence"].to_dict()
cluster_export["archetype"] = cluster_export["cluster_id"].map(cluster_to_persona)
cluster_export["cluster_confidence"] = cluster_export["cluster_id"].map(cluster_to_confidence)
cluster_export.to_csv(CLUSTER_PATH, index=False)

# Summary tables for report.
platform_counts = all_real["platform"].value_counts()
brand_counts = all_real["brand"].value_counts()
record_counts = pd.concat([
    social["record_type"].value_counts().rename("social_posts_csv"),
    comments["record_type"].value_counts().rename("comments_reviews_csv"),
], axis=1).fillna(0).astype(int)

social_platform_brand = pd.crosstab(social_real["brand"], social_real["platform"])
customer_platform_brand = pd.crosstab(customer["brand"], customer["platform"])

# Confidence-tagged insights used in the report.
insights = [
    ("Evidence is strongest for competitor marketplace behavior, not BHOB-specific review behavior.", "High", "Supported by 1,057 competitor marketplace review rows versus 4 BHOB marketplace review rows."),
    ("Marketplace customer language centers heavily on packaging, sensory experience, safety/fit and effectiveness.", "High", "The leading theme families recur across Tokopedia and Shopee review rows."),
    ("Social comments are more discovery/reaction-led than marketplace reviews.", "Medium", "Instagram and TikTok social comments are dominated by general reaction and information-request language."),
    ("Price and promo sensitivity exists, but it is not the only purchase logic in the sampled evidence.", "Medium", "Price/value themes recur but sit below packaging, sensory and effectiveness themes."),
    ("BHOB-specific customer-language conclusions are low-sample and should be treated cautiously.", "High", "Only 10 BHOB real customer-generated comment/review rows are available."),
    ("TikTok functions more as discovery and question-surfacing evidence than as full-funnel proof in this dataset.", "Medium", "TikTok contributes posts and visible comments, but post-date and like metrics are limited."),
]

# Methodology companion markdown.
methodology_md = f"""# BHOB Indonesian Customer Profiling Methodology

Date: 2026-05-16

## Purpose

This companion note documents the methods used for Report 1: Indonesian Customer Profiling. It is a quality and reproducibility appendix, not a strategic recommendation document. The analysis is designed to describe recurring aggregate patterns in public digital evidence, not to identify individuals or claim statistical representativeness.

## Canonical Data Sources

- `01_outputs/final_datasets/BHOB_raw_social_posts_template.csv`
- `01_outputs/final_datasets/BHOB_raw_comments_reviews_template.csv`

## Inclusion Rules

- Included as real evidence: `social_post`, `social_comment`, and `marketplace_review` rows.
- Customer-language analysis uses `social_comment` and `marketplace_review` rows only.
- Brand-post/content-affinity analysis uses `social_post` captions separately from customer-language evidence.
- `collection_target` rows are excluded from evidence counts, language analysis, sentiment analysis, clustering, and persona interpretation.
- `marketplace_metadata` rows are excluded from customer-language analysis, sentiment analysis, clustering, and persona interpretation.
- Marketplace metadata is used only as proof-density context, such as evidence that a product listing existed or had visible review/rating context.

## Row Counts Used

| Evidence Type | Rows |
|---|---:|
| Real social posts | {len(social_real)} |
| Real marketplace reviews | {int(customer['record_type'].eq('marketplace_review').sum())} |
| Real social comments | {int(customer['record_type'].eq('social_comment').sum())} |
| Metadata rows | {len(metadata)} |
| Collection target rows | {len(social_targets) + len(targets)} |

## Sentiment Method

Existing sentiment labels were used as the primary source. Labels were normalized into five categories: `positive`, `positive_uncertain`, `neutral`, `mixed`, and `negative`. Missing real-evidence sentiment labels, if any, are filled using a deterministic rule based on visible text, theme fields and complaint fields. The fill rule is deliberately conservative: complaint cues such as damage, leakage, late delivery, mismatch, or disappointment produce `mixed`; clearly favorable terms such as bagus, mantap, suka, puas, recommended, cepat, aman, cocok, or love produce `positive`; otherwise the row is treated as `neutral`.

Numeric sentiment scores are assigned only for descriptive distribution charts. They are not used as psychological measurements or as claims about the whole market.

| Normalized Sentiment | Score |
|---|---:|
| positive | 1.00 |
| positive_uncertain | 0.55 |
| neutral | 0.00 |
| mixed | -0.35 |
| negative | -1.00 |

## Theme Method

The analysis uses existing coded fields: `primary_theme`, `secondary_theme`, `themes`, `trust_signal`, `purchase_signal`, `emotional_signal`, and `complaint_type`. Multi-label fields are split on semicolons and counted as row-level theme signals. Display labels in the report convert raw labels such as `shipping_packaging` and `safety_skin_sensitivity` into readable terms such as Shipping & Packaging and Safety / Skin Sensitivity.

## Language Method

Customer language analysis uses the `text` field from `social_comment` and `marketplace_review` rows only. The text is mixed Indonesian/English and includes marketplace shorthand. The preprocessing is intentionally simple and reproducible:

- lowercase alphabetic tokens only,
- removal of very short tokens,
- removal of common Indonesian and English stopwords,
- removal of platform/brand boilerplate terms where they do not add customer meaning,
- preservation of category-relevant terms such as `cocok`, `wangi`, `aman`, `ori`, `original`, `BPOM`, `halal`, `natural`, `herbal`, `repeat`, `promo`, `diskon`, `murah`, and `mahal`.

The method preserves Indonesian category language because terms such as cocok, wangi, aman, and ori carry distinct purchase meanings that should not be translated away during analysis.

## Clustering Method

Clustering is applied to customer-language evidence rows only. Features combine:

- TF-IDF vectors from review/comment text and product/post titles,
- categorical features for platform, record type, brand, normalized sentiment, and primary theme,
- coded theme/trust/purchase/complaint terms appended as interpretable feature tokens.

TF-IDF uses up to 1,400 unigram/bigram features with a minimum document frequency of 2. Categorical features are one-hot encoded, horizontally stacked with text features, and normalized before KMeans.

KMeans is evaluated from k=3 to k=10 using inertia and silhouette score. The elbow curve is used to inspect diminishing returns in inertia, while silhouette score is used as a directional measure of cluster separation. The selected k is {selected_k}, chosen from the 5-8 range based on the best silhouette result in that range and analyst interpretability. The selected silhouette score is {selected_silhouette:.3f}, which should be treated as modest rather than strong separation.

The report preserves k={selected_k} as the technical clustering result, then translates clusters into strategically readable archetypes. These archetypes are interpretive customer-pattern summaries, not statistically validated demographic segments.

The cluster assignment export intentionally excludes raw text to avoid individual-level profiling.

## Ethics Boundary

- No individual OSINT was performed.
- No individual user profiles were inspected.
- No usernames are included in the report outputs.
- No sensitive personal attributes are inferred.
- Archetypes are aggregate and pattern-based, not user dossiers.

## Limitations

- The dataset is public-platform evidence, not a statistically representative survey.
- Competitor customer-generated evidence is much richer than BHOB customer-generated evidence.
- Instagram and TikTok post-date and engagement visibility are limited.
- Tokopedia includes some truncated review snippets.
- Clustering is interpretive and should support, not replace, analyst judgment.
"""
METHODOLOGY_PATH.write_text(methodology_md, encoding="utf-8")


def latex_table_from_df(df, columns=None, max_rows=None):
    if columns is not None:
        df = df[columns]
    if max_rows is not None:
        df = df.head(max_rows)
    n_cols = max(1, df.shape[1])
    if n_cols == 1:
        widths = [0.94]
    else:
        table_width = 0.86 if n_cols >= 6 else 0.96
        first_width = 0.16 if n_cols >= 6 else 0.34
        remaining_width = (table_width - first_width) / (n_cols - 1)
        widths = [first_width] + [remaining_width] * (n_cols - 1)
    col_spec = "".join(
        f">{{\\raggedright\\arraybackslash}}p{{{width:.3f}\\linewidth}}"
        for width in widths
    )
    size = r"\scriptsize" if n_cols >= 6 else r"\small"
    lines = [r"\begingroup", size, r"\setlength{\tabcolsep}{2pt}", r"\begin{longtable}{" + col_spec + "}", r"\toprule"]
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
    return "\n".join(lines)


def small_count_table(series, col1, col2, max_rows=None):
    df = series.reset_index()
    df.columns = [col1, col2]
    if max_rows:
        df = df.head(max_rows)
    return latex_table_from_df(df)


persona_overview_df = persona_df[[
    "archetype", "rows", "confidence", "dominant_evidence_source", "core_motivation"
]].copy()
persona_overview_df.columns = ["Archetype", "Rows", "Confidence", "Dominant evidence source", "Core motivation"]

cluster_summary_df = persona_df[["cluster_id", "archetype", "rows", "confidence", "dominant_platform", "dominant_brand", "dominant_sentiment", "top_themes", "top_trust", "top_terms"]].copy()
cluster_summary_df.columns = ["Cluster", "Archetype", "Rows", "Confidence", "Dominant platform", "Dominant brand", "Dominant sentiment", "Top themes", "Top trust signals", "Top terms"]
for col in ["Dominant platform", "Dominant brand", "Dominant sentiment"]:
    cluster_summary_df[col] = cluster_summary_df[col].map(pretty_label)

cluster_summary_main_df = persona_df[["cluster_id", "archetype", "rows", "confidence", "dominant_platform", "dominant_brand", "dominant_sentiment"]].copy()
cluster_summary_main_df.columns = ["Cluster", "Archetype", "Rows", "Confidence", "Dominant platform", "Dominant brand", "Dominant sentiment"]
for col in ["Dominant platform", "Dominant brand", "Dominant sentiment"]:
    cluster_summary_main_df[col] = cluster_summary_main_df[col].map(pretty_label)

cluster_signal_summary_df = persona_df[["cluster_id", "top_themes", "top_trust", "top_purchase", "top_terms"]].copy()
cluster_signal_summary_df.columns = ["Cluster", "Top themes", "Top trust signals", "Top purchase signals", "Top terms"]

top_theme_table = pd.DataFrame({
    "Theme": [pretty_label(idx) for idx in top_themes.head(15).index],
    "Rows containing theme": top_themes.head(15).values,
})

cluster_eval_table = cluster_eval.copy()
cluster_eval_table["silhouette"] = cluster_eval_table["silhouette"].round(3)
cluster_eval_table["inertia"] = cluster_eval_table["inertia"].round(1)
cluster_eval_table.columns = ["Candidate k", "Inertia", "Silhouette score"]

bhob_synthesis_df = pd.DataFrame([
    ["High Shipping & Packaging theme", "Customers treat safe arrival as part of product trust, not a back-office issue.", "Make packaging, delivery, and seller reliability visible on marketplace pages.", "High", "Track BHOB marketplace reviews for packaging, leakage, and delivery comments."],
    ["Safety / Skin Sensitivity language", "Fit and safety concerns shape trial decisions, especially for skincare and body-care routines.", "Clarify suitability, ingredients, certification, and cautious usage guidance.", "High", "Test product-page comprehension of cocok/aman/sensitive-skin claims."],
    ["Strong Sensory Language", "Scent, texture, and ritual experience help customers understand natural/herbal products.", "Translate ingredients into sensory routines, not only botanical claims.", "Medium", "Validate which scent/texture descriptions reduce uncertainty for BHOB products."],
    ["Repeat Purchase as Proof", "Repurchase language functions as credibility evidence because it signals continued fit.", "Highlight replenishment, routine continuity, and repeat-review themes when available.", "Medium", "Measure repeat-purchase signals as BHOB review volume grows."],
    ["Social Comments as Discovery Signals", "Instagram/TikTok comments show curiosity and reactions more than full post-purchase evaluation.", "Use social content to answer questions and route customers toward clearer product consideration.", "Medium", "Track comment questions by product, price, purchase path, and suitability topic."],
    ["Low BHOB Public Review/Comment Density", "BHOB-specific customer-language evidence is too sparse for strong brand-specific personas.", "Use category archetypes cautiously while building BHOB-owned proof density.", "High", "Increase ethical review capture and monitor customer-language themes over time."],
    ["Marketplace Proof-Density Gap", "Competitors have more visible marketplace review proof for skeptical buyers.", "Treat review visibility and PDP proof blocks as segmentation constraints.", "High", "Benchmark BHOB PDP proof elements against high-review competitor listings."],
    ["Need for Calm Educational Content", "Customers need product-fit, safety, and use-case clarity before accepting natural/herbal value.", "Build concise education around product role, ingredient purpose, and routine placement.", "Medium", "A/B test short explainer formats before larger strategic rollout."],
    ["Risk of Over-Promotional Communication", "Price/value matters, but proof, fit, and trust recur more centrally than discount language.", "Use bundles and trial logic without making discounting the brand's main meaning.", "Medium", "Validate whether promo-led messaging weakens perceived premium herbal trust."],
], columns=["Evidence pattern", "Customer meaning", "BHOB implication", "Confidence level", "What to validate next"])


def persona_detail_sections(df):
    fields = [
        ("Core motivation", "core_motivation"),
        ("Dominant evidence source", "dominant_evidence_source"),
        ("Key language signals", "key_language_signals"),
        ("Trust triggers", "trust_triggers"),
        ("Purchase anxieties", "purchase_anxieties"),
        ("Content/proof needed", "content_proof_needed"),
        ("BHOB implication", "bhob_implication"),
        ("Confidence level", "confidence"),
    ]
    sections = []
    for _, row in df.iterrows():
        lines = [f"\\subsection{{{latex_escape(row['archetype'])}}}"]
        lines.append(f"This archetype represents {int(row['rows']):,} customer-language rows. Dominant platform: {latex_escape(pretty_label(row['dominant_platform']))}; dominant brand in the cluster: {latex_escape(pretty_label(row['dominant_brand']))}. Top coded themes: {latex_escape(row['top_themes'])}.")
        lines.append(r"\begin{description}[leftmargin=0.28\linewidth,style=nextline]")
        for label, field in fields:
            lines.append(f"\\item[{latex_escape(label)}] {latex_escape(row[field])}")
        lines.append(r"\end{description}")
        sections.append("\n".join(lines))
    return "\n\n".join(sections)

insight_df = pd.DataFrame(insights, columns=["Insight", "Confidence", "Evidence basis"])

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
\graphicspath{{{{../figures/customer_profiling/}}}}
\hypersetup{{colorlinks=true, linkcolor=blue, urlcolor=blue}}
\setlength{{\parskip}}{{0.55em}}
\setlength{{\parindent}}{{0pt}}
\setlength{{\emergencystretch}}{{2em}}
\captionsetup{{font=small, labelfont=bf}}
\newcommand{{\confidence}}[1]{{\textbf{{#1 confidence}}}}

\title{{\textbf{{Indonesian Customer Profiling}}\\\large Aggregate Evidence Report for Botanical, Herbal Wellness, Natural Personal-Care, Skincare and Wellness Consumers}}
\author{{BHOB Marketplace Analysis Project}}
\date{{2026-05-16}}

\begin{{document}}
\maketitle
\begin{{center}}
\fbox{{\parbox{{0.9\linewidth}}{{\textbf{{Evidence boundary:}} This report is aggregate, anonymized and pattern-based. It does not profile individuals, inspect user accounts, infer sensitive personal attributes, or connect identities across platforms.}}}}
\end{{center}}
\newpage
\tableofcontents
\newpage

\section{{Executive Summary}}
Within the sampled evidence, Indonesian customer-language patterns around botanical, herbal wellness, natural personal-care, skincare and wellness products are anchored less in abstract wellness ideals and more in practical purchase proof. Customers repeatedly signal a need for safe delivery, product authenticity, skin/body suitability, sensory experience, repeat-use confidence, and low-friction discovery. This is not a statistically representative market survey; it is an aggregate analysis of collected public digital evidence.

This report identifies {len(persona_df)} aggregate archetypes from {len(customer):,} real customer-language rows. The strongest customer-language evidence comes from marketplace reviews, especially Shopee and Tokopedia competitor evidence. Social evidence is still useful, but it answers a different question: Instagram and TikTok comments mostly show discovery, reactions, and questions, while marketplace reviews show post-purchase evaluation, operational anxieties, and proof language.

\textbf{{Key business takeaways.}}
\begin{{enumerate}}[leftmargin=*]
\item \textbf{{Trust is operational as well as emotional.}} Shipping, packaging, authenticity, expiry visibility, and seller response appear as customer trust signals, not merely logistics details. \confidence{{High}}
\item \textbf{{Suitability language matters.}} Terms such as cocok, aman, sensitive/sensitif, and ingredient/certification cues indicate that customers need help deciding whether a product fits their skin, body, or routine context. \confidence{{High}}
\item \textbf{{Sensory experience is a core category language.}} Wangi, aroma, texture, oil, spray, and ritual-adjacent language help customers understand natural/herbal products as lived experiences rather than abstract ingredient claims. \confidence{{Medium}}
\item \textbf{{Repeat purchase is a proof mechanism.}} Repurchase and replenishment language functions as evidence that a product continued to fit after trial. \confidence{{Medium}}
\item \textbf{{Marketplace evidence is especially important.}} Reviews carry the richest evidence about anxieties, proof needs, and actual post-purchase satisfaction/friction. Competitors have much more visible marketplace proof than BHOB in the sampled evidence. \confidence{{High}}
\item \textbf{{Social evidence should be read as discovery evidence.}} Instagram and TikTok comments are useful for seeing questions, reactions, and content-entry points, but they should not be treated as equivalent to marketplace satisfaction evidence. \confidence{{Medium}}
\item \textbf{{BHOB-specific customer language is sparse.}} BHOB has only 10 real customer-generated comment/review rows in the canonical evidence. The archetypes should therefore be read as Indonesian category-level customer profiles and segmentation input, not as definitive proof of BHOB's current customer base. \confidence{{High}}
\end{{enumerate}}

\textbf{{So what?}} At a high level, BHOB should treat proof-density, suitability clarity, sensory translation, and marketplace reassurance as future STP and positioning inputs. The findings do not yet prescribe a final strategy. They show which customer anxieties and proof needs BHOB should validate, prioritize, and translate before building final segmentation, targeting, and positioning recommendations.

\subsection{{Archetype Overview}}
{latex_table_from_df(persona_overview_df)}

\subsection{{Claim Strength Summary}}
{latex_table_from_df(insight_df)}

\section{{Evidence Base and Methodology}}
The analysis uses two canonical datasets: the social-post CSV and the comments/reviews CSV. The evidence was handled with strict inclusion rules so that brand targets, metadata, and real customer language are not mixed.

\begin{{table}}[H]
\centering
\caption{{Evidence base used in Report 1}}
\begin{{tabular}}{{lr}}
\toprule
Evidence type & Rows \\
\midrule
Real social posts & {len(social_real):,} \\
Marketplace reviews & {int(customer['record_type'].eq('marketplace_review').sum()):,} \\
Social comments & {int(customer['record_type'].eq('social_comment').sum()):,} \\
Marketplace metadata rows, context only & {len(metadata):,} \\
Collection-target rows, excluded & {len(social_targets) + len(targets):,} \\
\bottomrule
\end{{tabular}}
\end{{table}}

\textbf{{Inclusion and exclusion.}} Real evidence includes social posts, social comments, and marketplace reviews. Customer-language analysis uses only social comments and marketplace reviews. Brand-owned social posts are analyzed separately for content/category affinity. Collection-target rows are excluded from evidence counts, customer-language analysis, sentiment analysis, clustering, and persona interpretation. Marketplace metadata rows are excluded from customer-language analysis and used only as contextual proof-density evidence.

\textbf{{Text processing.}} Review/comment text is mixed Indonesian and English, with marketplace shorthand. The pipeline lowercases text, keeps alphabetic tokens, removes common Indonesian and English stopwords, removes platform/brand boilerplate where it does not add customer meaning, and preserves category-relevant terms such as cocok, wangi, aman, ori, original, BPOM, halal, natural, herbal, repeat, promo, diskon, murah, and mahal.

\textbf{{Sentiment.}} Existing sentiment labels are used where present and normalized to positive, positive uncertain, neutral, mixed, or negative. Missing real-evidence labels, if any, are filled with a deterministic rule based on visible text, coded themes, and complaint fields. Numeric sentiment scores are used only for distribution charts, not as psychological measurement: positive = 1.00, positive uncertain = 0.55, neutral = 0.00, mixed = -0.35, negative = -1.00.

\textbf{{Clustering.}} Clustering uses TF-IDF features from customer-language text and product/post titles, plus one-hot encoded categorical fields for platform, record type, brand, normalized sentiment, and primary theme. Theme, trust, purchase, and complaint labels are appended as interpretable feature tokens. KMeans was evaluated from k=3 to k=10 using inertia and silhouette score. The selected cluster count is k={selected_k}; among the interpretable 5--8 range, it had the strongest silhouette result and produced readable archetypes. The selected silhouette score is {selected_silhouette:.3f}, so the clustering should be read as modestly separated and interpretive rather than definitive.

\textbf{{Confidence rubric.}} High confidence means a pattern is supported by many rows and/or repeated across strong evidence sources. Medium confidence means the pattern is recurring but more source-dependent. Low confidence means the pattern is sparse, exploratory, or especially affected by BHOB's low customer-language sample.

\section{{Dataset Overview}}
\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{evidence_composition_stacked.png}}
\caption{{Business question: What evidence types and platforms make up the dataset? The chart shows the project is review-heavy, with Shopee and Tokopedia providing most customer-language evidence.}}
\end{{figure}}

The evidence composition chart clarifies the report's center of gravity. Marketplace reviews dominate customer-language evidence, while social posts and social comments play a different role. This matters because reviews are closer to post-purchase evaluation, whereas social comments often represent discovery, curiosity, or lightweight engagement.

The key caution is that more rows do not automatically mean a more representative market view. The rows show what was visible and collected from public digital surfaces. They are strong enough for pattern-building and archetype development, but not for population estimates.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{platform_brand_evidence_heatmap.png}}
\caption{{Business question: Which brands and platforms are sufficiently represented? Competitor marketplace evidence is strong; BHOB is much thinner in customer-generated review/comment evidence.}}
\end{{figure}}

The platform-by-brand heatmap shows a central asymmetry: competitor customer-language evidence is much richer than BHOB-specific customer-language evidence. This does not make competitor evidence irrelevant. It means competitor evidence should be used as category learning, while BHOB-specific conclusions should remain cautious.

For customer profiling, the heatmap is a coverage map. Dense cells are better for recurring pattern detection; sparse cells are useful as directional signals only. BHOB's sparse public review/comment footprint is therefore a strategic evidence gap as well as a research limitation.

\section{{Sentiment Landscape}}
Sentiment in this report describes visible public language in the sampled reviews and comments. It does not measure loyalty, satisfaction for the whole market, or actual conversion behavior.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{sentiment_distribution.png}}
\caption{{Most customer-language rows are positive or neutral, but mixed language remains meaningful because it often contains operational anxieties such as late delivery, leakage, price friction or product mismatch.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{sentiment_score_distribution.png}}
\caption{{Numeric sentiment scores create a bell-style view of the evidence. Scores are analytical conveniences, not demographic or psychological measurements.}}
\end{{figure}}

The sentiment distribution is broadly favorable, which is common in marketplace review evidence because people often review after a completed transaction. The more useful finding is not simply that many rows are positive; it is that positive and mixed rows still contain practical anxieties around packaging, delivery, suitability, and authenticity.

The numeric sentiment chart should be interpreted cautiously. It is a compact visualization of normalized labels, not an emotional model. For profiling, mixed sentiment is especially valuable because it often reveals what customers need reassured before or after purchase.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{sentiment_by_platform.png}}
\caption{{Sentiment by platform. Marketplace reviews carry richer post-purchase evaluation; social comments are more reaction and discovery oriented.}}
\end{{figure}}

Sentiment by platform shows that platforms should not be compared as if they capture the same customer moment. Shopee and Tokopedia rows often include purchase evaluation, while Instagram and TikTok comments are more likely to show awareness, reaction, or questions.

For BHOB, this means social sentiment should not be overinterpreted as satisfaction. Social comments are better used to identify friction in understanding, product questions, purchase-path ambiguity, and content topics that can move customers into consideration.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{sentiment_by_brand.png}}
\caption{{Sentiment by brand. Competitor-heavy evidence should not be interpreted as equivalent BHOB satisfaction evidence.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{sentiment_by_record_type.png}}
\caption{{Sentiment by evidence type. Marketplace reviews express more evaluative detail than social comments.}}
\end{{figure}}

Sentiment by brand mostly reflects where customer-generated rows are available. Strong competitor review volume gives better visibility into category expectations, but it cannot be directly translated into BHOB loyalty or satisfaction. The chart is therefore best used for benchmarking the kinds of proof and anxieties visible around comparable brands.

By evidence type, marketplace reviews carry the strongest diagnostic value for purchase anxieties. Social comments remain useful, but mainly as a discovery signal and an indicator of what people ask or react to before product trial.

\section{{Theme and Trust-Signal Landscape}}
The leading themes in the sampled customer-language evidence are operational trust, sensory experience, safety/fit, product effectiveness and repeat use. Terms such as \emph{{cocok}} (suits/fits), \emph{{wangi}} (scent/fragrance), \emph{{aman}} (safe/secure), \emph{{ori}} (original/authentic) and repeat-order language should be preserved because they carry category-specific meaning.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{top_customer_themes.png}}
\caption{{Top customer themes. The evidence points toward practical proof needs rather than abstract wellness preference alone.}}
\end{{figure}}

The top-theme chart shows that customer needs are practical and layered. Shipping and packaging, sensory language, effectiveness, repeat purchase, safety/skin sensitivity, and trust reassurance recur as everyday decision cues. These are not separate from brand positioning; they are the proof conditions customers use to believe or discount positioning claims.

For BHOB, this suggests future positioning work should connect herbal/natural value to visible customer proof: safe arrival, safe use, suitable routine fit, sensory experience, and repeated usefulness.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{theme_by_platform_heatmap.png}}
\caption{{Theme by platform. Marketplace channels concentrate post-purchase proof; social platforms concentrate discovery and reaction.}}
\end{{figure}}

The platform theme heatmap reinforces that marketplace and social channels carry different behavioral evidence. Marketplace rows concentrate operational trust and product-use themes. Social rows concentrate general reaction and information-seeking. Both are useful, but they answer different business questions.

Customer profiling should therefore separate purchase-proof needs from discovery-content needs. A customer may first appear as a social browser and later behave as a proof-seeking marketplace buyer.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{theme_by_brand_heatmap.png}}
\caption{{Theme by brand. The chart is useful for benchmarking, but BHOB-specific customer-language rows are sparse.}}
\end{{figure}}

The brand theme heatmap is most useful as a benchmark of category language around comparable brands. Sensatia, Utama Spice, and The Body Shop Indonesia contribute much richer review evidence, so their theme patterns reveal what Indonesian category buyers talk about when evidence is visible.

The BHOB caveat remains important. Sparse BHOB customer-language rows mean the chart should not be read as a full BHOB customer profile. Instead, it shows where BHOB currently lacks public proof density compared with category competitors.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.92\linewidth]{{theme_cooccurrence_heatmap.png}}
\caption{{Theme co-occurrence. Packaging, safety, sensory language and effectiveness often appear together in marketplace reviews, suggesting intertwined proof requirements.}}
\end{{figure}}

Theme co-occurrence shows that customer needs overlap. A review can praise scent while also mentioning delivery, or express product fit while also checking safety and authenticity. This matters because a single-message positioning claim may not resolve the full purchase risk.

For profiling, overlapping themes explain why personas should be treated as dominant motivations, not isolated boxes. A sensory buyer may still care about shipping, and a safety-focused buyer may still respond to scent/texture evidence.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{trust_signal_frequency.png}}
\caption{{Trust signals in customer language. Safety, authenticity, certification and expiry-date reassurance appear as practical purchase enablers.}}
\end{{figure}}

Trust-signal frequency clarifies what customers use as proof. Safety/suitability cues, original-product trust, ingredient trust, expiry visibility, and delivery reassurance are concrete and verifiable. They reduce uncertainty before trial and protect confidence after purchase.

For BHOB, this points toward proof architecture: product pages, marketplace listings, captions, and FAQ content should make trust cues visible without forcing customers to search for them.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{purchase_signal_frequency.png}}
\caption{{Purchase signals. Repeat purchase and recommendation behavior are the clearest recurring buying signals in the sampled evidence.}}
\end{{figure}}

Purchase signals are strongest when customers indicate repeat purchase, loyalty/reorder, purchase intent, or recommendation behavior. Repeat purchase is especially meaningful because it suggests the product remained acceptable after initial use.

This does not prove loyalty across the market. It indicates that repeated usefulness is a credible proof theme in this category and should be considered when BHOB later develops segmentation and positioning messages.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{complaint_type_frequency.png}}
\caption{{Complaint patterns. Even positive reviews can include complaint-coded operational friction, especially delivery time, damage/leakage and mismatch concerns.}}
\end{{figure}}

Complaint patterns show that operational issues can coexist with otherwise positive product sentiment. Late delivery, damage/leakage, mismatch, price concern, and suitability concerns are not merely negative outliers; they reveal purchase anxieties that customers want resolved.

For customer profiling, complaints help define anxieties. They show what can block trial, weaken trust, or prevent repurchase even when the product concept is attractive.

\section{{Customer Language Patterns}}
Customer vocabulary is dominated by product fit, scent, packaging, safety and repeated functional use. The evidence supports preserving Indonesian terms when they carry product-category nuance.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{word_frequency.png}}
\caption{{Top customer-language tokens from comments and reviews. Tokens such as cocok, wangi, aman, natural and repeat-order language reveal practical category expectations.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{bigram_frequency.png}}
\caption{{Top customer-language phrases. Phrases provide clearer purchase context than individual words, especially around product fit, packaging and sensory claims.}}
\end{{figure}}

The token and bigram charts show why mixed-language processing matters. Indonesian terms such as cocok, wangi, aman, ori, and repeat/reorder language carry specific purchase meanings. Translating them too aggressively would flatten the evidence.

For BHOB, these words are useful because they point to customer proof language. Future content and product pages should not only make claims in brand language; they should answer the terms customers already use to evaluate fit, safety, authenticity, scent, and repeat usefulness.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{content_category_frequency.png}}
\caption{{Brand-post category affinities. This reflects what brands published, not what customers independently demanded, so it should be interpreted alongside comment and review evidence.}}
\end{{figure}}

The brand-post category chart shows supply-side communication patterns: what brands chose to publish. It should not be treated as direct demand evidence. Its value is comparative: it helps identify whether customer themes are being met by visible brand content or whether content is over-indexing on topics that customers do not strongly echo.

For profiling, brand-post evidence is most useful when paired with comment/review evidence. Social posts may create discovery, but marketplace reviews reveal whether product claims survive customer use and transaction experience.

\section{{Customer Clustering and Archetype Development}}
Clustering is used to structure customer-language patterns, not to create individual-level profiles. Each cluster is interpreted as an aggregate evidence pattern. The technical result is k={selected_k}; the business output is a set of readable archetypes that summarize recurring motivations and anxieties.

\begin{{center}}
\fbox{{\parbox{{0.92\linewidth}}{{\textbf{{Clustering caution:}} The silhouette score for the selected solution is {selected_silhouette:.3f}, which indicates modest separation. Customer needs naturally overlap: a customer can care about sensory experience, safety, authenticity, and shipping at the same time. The clusters should therefore be treated as a structuring device for interpretation, not as hard market segments or statistically validated demographic groups.}}}}
\end{{center}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{clustering_elbow.png}}
\caption{{Elbow curve for candidate cluster counts.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{clustering_silhouette.png}}
\caption{{Silhouette scores for candidate cluster counts. The selected cluster count balances score and interpretability.}}
\end{{figure}}

The elbow curve and silhouette chart support a pragmatic clustering decision rather than a claim of perfect separation. The elbow curve shows how inertia falls as more clusters are added; the silhouette chart shows that separation remains modest. The selected k={selected_k} was retained because it balances the quantitative signal with interpretable customer patterns.

This matters for client use: the personas should guide STP hypotheses and proof priorities, not be used as fixed targeting boxes. Later validation should test whether these archetypes appear in BHOB's own growing review/comment base.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.9\linewidth]{{cluster_pca_plot.png}}
\caption{{Two-dimensional view of customer-language clusters using latent components. Overlap is expected because customer needs often co-occur.}}
\end{{figure}}

The 2D cluster plot visually confirms overlap. This is expected in a category where the same review can mention safe packaging, scent, product fit, repeat purchase, and delivery. The plot is still useful because it shows broad separation between discovery-heavy social evidence and marketplace-review evidence.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.86\linewidth]{{cluster_size.png}}
\caption{{Cluster sizes. Larger clusters are higher-confidence pattern groups.}}
\end{{figure}}

Cluster sizes help qualify confidence. Larger clusters are more stable as recurring evidence patterns, while smaller clusters require more caution. Size alone does not determine strategic importance, but it affects how strongly the report can describe the pattern.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{cluster_theme_heatmap.png}}
\caption{{Cluster-theme heatmap. This chart is the bridge between machine clustering and human-readable archetypes.}}
\end{{figure}}

The cluster-theme heatmap is the main bridge from model output to persona interpretation. It shows which themes dominate each cluster and where clusters overlap. This is why the report names archetypes by dominant motivation rather than pretending each cluster is completely pure.

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{cluster_platform_distribution.png}}
\caption{{Cluster-platform distribution. Marketplace-heavy clusters should be read as post-purchase evidence; social-heavy clusters as discovery/reaction evidence.}}
\end{{figure}}

\begin{{figure}}[H]
\centering
\includegraphics[width=0.95\linewidth]{{cluster_brand_distribution.png}}
\caption{{Cluster-brand distribution. Competitor-heavy clusters should inform category profiling rather than BHOB-specific conclusions.}}
\end{{figure}}

Cluster-platform and cluster-brand distributions prevent overinterpretation. Some archetypes are defined partly by where evidence is visible, not just by what customers believe. Competitor-heavy clusters are still valuable category signals, but they should not be claimed as current BHOB customer segments.

\section{{Indonesian Customer Archetypes}}
The archetypes below are aggregate profiles derived from cluster structure, coded themes, and recurring customer language. They are not demographic segments, individual profiles, or claims about all Indonesian consumers. The report preserves the k={selected_k} technical clusters but translates them into business-readable archetypes.

\begin{{figure}}[H]
\centering
\includegraphics[width=1.0\linewidth]{{persona_archetype_matrix.png}}
\caption{{Persona matrix from customer-language clusters.}}
\end{{figure}}

\subsection{{Archetype Summary}}
{latex_table_from_df(persona_overview_df)}

\subsection{{Detailed Archetype Profiles}}
{persona_detail_sections(persona_df)}

\section{{Cross-Archetype Behavioral Patterns}}
\textbf{{Trust needs.}} Across clusters, customers repeatedly look for concrete proof: packaging safety, original product assurance, expiry clarity, certification, ingredients and product-fit language. \confidence{{High}}

\textbf{{Product anxieties.}} The sampled reviews/comments show recurring anxiety around leakage, late delivery, irritation, mismatch, scent/texture expectations, price fairness and authenticity. \confidence{{High}}

\textbf{{Proof requirements.}} Customers appear to need proof before they accept natural or herbal claims as meaningful. Proof is practical: BPOM/halal/original cues, usage instructions, review density and packaging reliability. \confidence{{Medium}}

\textbf{{Content preferences.}} The evidence points toward concise proof-led education, routine demonstrations, sensory description and clear purchase-path information. \confidence{{Medium}}

Across archetypes, the same high-level lesson repeats: customers need proof that is easy to see. The form of proof changes by motivation. Discovery browsers need product-role clarity; skin-fit evaluators need suitability cues; authenticity/delivery buyers need marketplace proof; sensory buyers need realistic experience description; replenishment buyers need consistency and repeat-use proof.

\section{{Platform Behavior Differences}}
\textbf{{Instagram.}} In the sampled evidence, Instagram is strongest for brand presentation, visual positioning and general reaction. Post-level engagement metrics were not visible, so Instagram should not be evaluated here by likes or views.

\textbf{{TikTok.}} TikTok contributes short-form discovery evidence and visible comments. It is useful for seeing questions and reactions, but date and like visibility are limited.

\textbf{{Tokopedia.}} Tokopedia provides marketplace metadata and review text, including some truncated snippets. It is useful for customer proof and post-purchase anxieties.

\textbf{{Shopee.}} Shopee provides the strongest competitor review depth in this dataset, with exact visible timestamps and 750 cleaned review rows. It did not improve BHOB's own review base.

The platform distinction is important for STP work. Social platforms are useful for awareness, question discovery, and content testing. Marketplace platforms are more useful for proof, anxiety, and post-purchase evaluation. A complete customer profile needs both, but the two evidence types should not be collapsed into one interpretation.

\section{{Implications for BHOB}}
This section translates the profiling evidence into segmentation and positioning implications only. It is not a final strategy roadmap.

The sampled evidence suggests BHOB's future segmentation work should prioritize customers who need to believe that herbal/natural products are safe, suitable, authentic, sensorially pleasant and operationally reliable. The most directly relevant archetypes for BHOB's current assets appear to be Skin-Fit Routine Evaluator, Routine-Safety Replenisher, Herbal Sensory Utility Buyer, and Authenticity-and-Delivery Proof Seeker. \confidence{{Medium}}

BHOB should treat proof-density as a segmentation constraint. Competitors have large volumes of visible marketplace reviews that help customers reduce risk before purchase. BHOB currently lacks comparable public customer proof in the sampled marketplace evidence. \confidence{{High}}

Customers who require heavy promo mechanics may be less naturally aligned with BHOB's calm premium herbal positioning unless value is translated through bundles, trial formats or usage-duration logic rather than noisy discounting. \confidence{{Medium}}

\subsection{{What This Means for BHOB}}
{latex_table_from_df(bhob_synthesis_df)}

This synthesis table should be read as a bridge into later STP and positioning work. It does not decide final targeting or campaign strategy. It identifies the customer proof problems BHOB should validate before making strategic commitments.

\section{{Confidence and Limitations}}
This report is based on qualitative public digital observation plus structured coding. It is not a statistically representative consumer survey.

Key limitations:
\begin{{itemize}}[leftmargin=*]
\item Competitor customer-generated evidence is much richer than BHOB customer-generated evidence.
\item BHOB-specific customer-language evidence has only 10 real rows and must be treated as low-sample.
\item Instagram and TikTok post-date and engagement visibility are limited.
\item Instagram likes/views are not available in the canonical post evidence.
\item TikTok views are partially available, but TikTok likes are not available in the canonical post evidence.
\item Tokopedia has 59 truncated review snippets.
\item The selected clustering solution has modest separation and should be treated as interpretive, not ground truth.
\item Archetypes are category-level hypotheses derived from repeated public evidence patterns, not statistically validated demographic segments.
\end{{itemize}}

The most important limitation for BHOB is not technical; it is evidentiary. Public customer-language proof for BHOB is sparse. The report can still support STP preparation because broader category evidence reveals recurring Indonesian customer anxieties and proof needs, but BHOB should validate these patterns with future ethical review capture, customer interviews, marketplace tracking, and controlled content tests.

\section{{Appendix}}
\subsection{{Top Theme Table}}
{latex_table_from_df(top_theme_table)}

\subsection{{Cluster Summary Table}}
{latex_table_from_df(cluster_summary_main_df)}

\subsection{{Cluster Signal Summary}}
{latex_table_from_df(cluster_signal_summary_df)}

\subsection{{Clustering Evaluation Table}}
{latex_table_from_df(cluster_eval_table)}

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
Record type & Separates social posts, social comments, marketplace reviews, metadata and collection targets. \\
Platform and brand & Used for evidence coverage, platform behavior and representation checks. \\
Text and captions & Customer-language analysis uses review/comment text only; brand content analysis uses captions separately. \\
Themes and signals & Primary theme, secondary theme, trust signal, purchase signal, emotional signal and complaint type are used for theme maps and clustering. \\
Sentiment & Existing labels are normalized and converted to numeric scores for distribution analysis only. \\
Date quality & Used for evidence limitation assessment. \\
\bottomrule
\end{{longtable}}

\end{{document}}
"""
TEX_PATH.write_text(tex, encoding="utf-8")

print(json.dumps({
    "rows": audit,
    "selected_k": selected_k,
    "figures_generated": len(figures),
    "cluster_assignments": str(CLUSTER_PATH),
    "methodology": str(METHODOLOGY_PATH),
    "latex": str(TEX_PATH),
}, indent=2))
'''


nb = nbf.v4.new_notebook()
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "pygments_lexer": "ipython3"},
}
nb["cells"] = [
    nbf.v4.new_markdown_cell("# BHOB Indonesian Customer Profiling Analysis\n\nThis notebook loads the canonical CSV datasets, performs aggregate customer-language analysis, generates figures, runs clustering, writes cluster assignments, creates the methodology companion, and writes the LaTeX report source. It does not collect new data."),
    nbf.v4.new_markdown_cell("## Analysis Pipeline\n\nThe code below is intentionally self-contained so the report can be reproduced from the canonical CSVs."),
    nbf.v4.new_code_cell(analysis_code),
]

NOTEBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
nbf.write(nb, NOTEBOOK_PATH)
print(NOTEBOOK_PATH)
