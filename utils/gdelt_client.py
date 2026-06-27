"""
Google News RSS client (menggantikan GDELT 2.0 API untuk menghindari RateLimit).
"""
import time
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote
from datetime import datetime
import polars as pl
import pandas as pd
from utils.constants import ACEH_KEYWORDS_GDELT, KABUPATEN_ACEH, TONE_NEGATIVE

_sentiment_classifier = None

def get_sentiment_classifier():
    global _sentiment_classifier
    if _sentiment_classifier is None:
        from transformers import pipeline
        print("Loading IndoBERT Sentiment Classifier... (Pertama kali mungkin agak lama untuk mengunduh model)")
        _sentiment_classifier = pipeline("sentiment-analysis", model="apriandito/indobert-sentiment-classifier")
    return _sentiment_classifier

def calculate_tone(text: str) -> float:
    try:
        classifier = get_sentiment_classifier()
        # IndoBERT max length is usually 512 tokens, we slice the text to be safe
        result = classifier(text[:512])[0]
        label = result['label'].lower()
        score = result['score']
        
        # Map label to GDELT tone scale (-10 to 10)
        # Model outputs: 'positif', 'negatif', 'netral' (in Indonesian)
        if label == "positif":
            return score * 10.0
        elif label == "negatif":
            return -score * 10.0
        else:
            return 0.0
    except Exception as e:
        print(f"Sentiment analysis error: {e}")
        return 0.0

def classify_tone(tone: float) -> str:
    """Klasifikasi nilai tone menjadi label Bahasa Indonesia."""
    if tone is None:
        return "Tidak diketahui"
    if tone > 0:
        return "Positif"
    elif tone >= -2:
        return "Netral"
    elif tone > -10:
        return "Negatif"
    else:
        return "Sangat Negatif"

def is_relevant(title: str, topic: str) -> bool:
    t = title.lower()
    if "aceh" not in t:
        return False
        
    if topic == "otsus":
        return any(w in t for w in ["otsus", "otonomi", "doka", "dana"])
    elif topic == "kemiskinan":
        return any(w in t for w in ["miskin", "kemiskinan", "rentan", "sejahtera"])
    elif topic == "korupsi_otsus":
        return any(w in t for w in ["korupsi", "penyelewengan", "tersangka", "kpk", "jaksa", "kasus", "sita", "periksa", "dakwa"])
    elif topic == "pembangunan":
        return any(w in t for w in ["bangun", "pembangunan", "infrastruktur", "proyek", "jalan", "jembatan", "gedung"])
    return True

def fetch_gdelt_for_topic(
    topic: str,
    timespan: str = "3months"
) -> pl.DataFrame:
    """
    Fetch artikel dari Google News RSS (sebelumnya GDELT) untuk topik tertentu di Aceh.
    """
    keywords = ACEH_KEYWORDS_GDELT.get(topic, [f"Aceh {topic}"])
    all_articles = []

    for kw in keywords:
        url = f"https://news.google.com/rss/search?q={quote(kw)}&hl=id&gl=ID&ceid=ID:id"
        try:
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                for item in root.findall('.//item'):
                    title = item.find('title').text if item.find('title') is not None else ""
                    
                    if not is_relevant(title, topic):
                        continue
                        
                    link = item.find('link').text if item.find('link') is not None else ""
                    pubDate = item.find('pubDate').text if item.find('pubDate') is not None else ""
                    source = item.find('source').text if item.find('source') is not None else "Google News"
                    
                    try:
                        dt = datetime.strptime(pubDate, "%a, %d %b %Y %H:%M:%S %Z")
                        seendate = dt.strftime("%Y%m%dT%H%M%SZ")
                    except:
                        seendate = datetime.now().strftime("%Y%m%dT%H%M%SZ")
                    
                    tone = calculate_tone(title)
                    
                    all_articles.append({
                        "url": link,
                        "title": title,
                        "domain": source,
                        "seendate": seendate,
                        "language": "Indonesian",
                        "sourcecountry": "ID",
                        "topic": topic,
                        "keyword_used": kw,
                        "tone": tone
                    })
        except Exception as e:
            print(f"Google News RSS error untuk '{kw}': {e}")
            continue
            
        time.sleep(0.5)

    if not all_articles:
        return pl.DataFrame()

    combined = pd.DataFrame(all_articles)
    combined = combined.drop_duplicates(subset=["url"])
    return pl.from_pandas(combined)

def get_tone_timeline(topic: str, timespan: str = "3months") -> pl.DataFrame:
    # Placeholder if ever needed
    return pl.DataFrame()

def get_tone_per_kabupaten(topic: str) -> pl.DataFrame:
    # Placeholder if ever needed
    return pl.DataFrame()
