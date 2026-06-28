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
    if tone >= 2.0:
        return "Sangat Positif"
    elif tone > 0.1:
        return "Positif"
    elif tone >= -0.1:
        return "Netral"
    elif tone > -2.0:
        return "Negatif"
    else:
        return "Sangat Negatif"

def is_relevant(title: str, topic: str) -> bool:
    # Google News appends ' - Source Name' at the end. Remove it to avoid false positives 
    # where "aceh" is only in the domain name (e.g. " - radaraceh.id")
    clean_title = title.rsplit(" - ", 1)[0].lower()
    
    if "aceh" not in clean_title:
        return False
        
    if topic == "otsus":
        return any(w in clean_title for w in ["otsus", "otonomi", "doka", "dana", "apba", "silpa", "alokasi"])
    elif topic == "kemiskinan":
        return any(w in clean_title for w in ["miskin", "kemiskinan", "rentan", "sejahtera", "stunting", "gizi", "pengangguran", "lapangan kerja", "bansos", "blt"])
    elif topic == "korupsi_otsus":
        return any(w in clean_title for w in ["korupsi", "penyelewengan", "tersangka", "kpk", "jaksa", "kasus", "sita", "periksa", "dakwa", "fiktif", "markup", "suap", "mafia", "bpk", "skandal"])
    elif topic == "pembangunan":
        return any(w in clean_title for w in ["bangun", "pembangunan", "infrastruktur", "proyek", "jalan", "jembatan", "gedung", "mangkrak", "irigasi", "fasilitas", "lahan"])
    return True

def fetch_gdelt_for_topic(
    topic: str,
    timespan: str = "3months",
    deep_search: bool = True
) -> pl.DataFrame:
    """
    Fetch artikel dari Google News RSS (sebelumnya GDELT) untuk topik tertentu di Aceh.
    Jika deep_search=True, akan melakukan iterasi berdasarkan tahun untuk mengambil lebih banyak artikel sejarah.
    """
    keywords = ACEH_KEYWORDS_GDELT.get(topic, [f"Aceh {topic}"])
    all_articles = []

    # Time chunks for deep search (from 2008 to current year)
    current_year = datetime.now().year
    time_chunks = []
    if deep_search:
        for y in range(2008, current_year + 1):
            time_chunks.append(f" after:{y}-01-01 before:{y}-12-31")
    else:
        time_chunks.append(f" when:{timespan}")

    for kw in keywords:
        for chunk in time_chunks:
            search_query = kw + chunk
            url = f"https://news.google.com/rss/search?q={quote(search_query)}&hl=id&gl=ID&ceid=ID:id"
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
                print(f"Google News RSS error untuk '{kw}' chunk '{chunk}': {e}")
                continue
                
            time.sleep(0.3)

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
