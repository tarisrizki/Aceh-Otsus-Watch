"""
GDELT 2.0 DOC API wrapper.
Tidak memerlukan API key. Gratis selamanya.
Dokumentasi: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
"""
import time
import polars as pl
import pandas as pd
from gdeltdoc import GdeltDoc, Filters
from utils.constants import ACEH_KEYWORDS_GDELT, KABUPATEN_ACEH, TONE_NEGATIVE

gd = GdeltDoc()


def classify_tone(tone: float) -> str:
    """Klasifikasi nilai tone GDELT menjadi label Bahasa Indonesia."""
    if tone is None:
        return "Tidak diketahui"
    if tone > -2:
        return "Positif"
    elif tone > -5:
        return "Netral"
    elif tone > -10:
        return "Negatif"
    else:
        return "Sangat Negatif"


def fetch_gdelt_for_topic(
    topic: str,
    timespan: str = "3months"
) -> pl.DataFrame:
    """
    Fetch artikel GDELT untuk topik tertentu di Aceh.

    Args:
        topic: salah satu dari 'kemiskinan', 'pendidikan', 'infrastruktur', 'kesehatan'
        timespan: '1month', '3months', '6months'

    Returns:
        DataFrame dengan kolom: url, title, domain, seendate, language,
                                sourcecountry, topic, keyword_used
    """
    keywords = ACEH_KEYWORDS_GDELT.get(topic, [f"Aceh {topic}"])
    all_articles = []

    for kw in keywords:
        try:
            f = Filters(
                keyword=kw,
                country="ID",
                timespan=timespan,
                num_records=250,
            )
            articles = gd.article_search(f)
            if articles is not None and len(articles) > 0:
                articles["topic"] = topic
                articles["keyword_used"] = kw
                all_articles.append(articles)
            time.sleep(1.5)  # Sopan ke GDELT server
        except Exception as e:
            print(f"GDELT error untuk '{kw}': {e}")
            continue

    if not all_articles:
        return pl.DataFrame()

    combined = pd.concat(all_articles, ignore_index=True)
    combined = combined.drop_duplicates(subset=["url"])
    return pl.from_pandas(combined)


def get_tone_timeline(topic: str, timespan: str = "3months") -> pl.DataFrame:
    """
    Ambil timeline tone/sentimen berita Aceh untuk topik tertentu.
    Return: DataFrame(date, avg_tone, article_count)
    """
    keywords = ACEH_KEYWORDS_GDELT.get(topic, [f"Aceh {topic}"])
    kw = keywords[0]  # Gunakan keyword pertama untuk timeline

    try:
        f = Filters(keyword=kw, country="ID", timespan=timespan)
        timeline = gd.timeline_search("timelinetone", f)
        if timeline is not None and len(timeline) > 0:
            return pl.from_pandas(timeline)
    except Exception as e:
        print(f"GDELT timeline error: {e}")

    return pl.DataFrame()


def get_tone_per_kabupaten(topic: str) -> pl.DataFrame:
    """
    Hitung rata-rata tone GDELT per kabupaten untuk topik tertentu.

    Return:
        DataFrame(kabupaten, avg_tone, article_count, sentiment_label)
    """
    articles = fetch_gdelt_for_topic(topic)
    if articles.is_empty():
        return pl.DataFrame()

    results = []
    title_col = "title" if "title" in articles.columns else None

    for kab in KABUPATEN_ACEH:
        if title_col:
            kab_articles = articles.filter(
                pl.col(title_col).str.contains(kab, literal=True)
            )
        else:
            kab_articles = pl.DataFrame()

        if len(kab_articles) > 0 and "tone" in kab_articles.columns:
            avg_tone = kab_articles["tone"].mean()
            count = len(kab_articles)
        else:
            avg_tone = TONE_NEGATIVE  # Default: tone negatif ringan
            count = 0

        results.append({
            "kabupaten": kab,
            "avg_tone": round(float(avg_tone), 2),
            "article_count": count,
            "sentiment_label": classify_tone(avg_tone),
        })

    return pl.DataFrame(results)
