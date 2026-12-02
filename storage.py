import json
import os
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

SUBSCRIBERS_FILE = DATA_DIR / "subscribers.json"
SENT_NEWS_FILE = DATA_DIR / "sent_news.json"

def load_json(file_path, default):
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return default
    return default

def save_json(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ---------- Subscribers ----------
def get_subscribers():
    return load_json(SUBSCRIBERS_FILE, [])

def add_subscriber(chat_id: int):
    subs = get_subscribers()
    if chat_id not in subs:
        subs.append(chat_id)
        save_json(SUBSCRIBERS_FILE, subs)
        return True
    return False

def remove_subscriber(chat_id: int):
    subs = get_subscribers()
    if chat_id in subs:
        subs.remove(chat_id)
        save_json(SUBSCRIBERS_FILE, subs)
        return True
    return False

# ---------- Sent News (جلوگیری از تکراری) ----------
def get_sent_news():
    return set(load_json(SENT_NEWS_FILE, []))

def mark_as_sent(news_ids: list):
    sent = get_sent_news()
    sent.update(news_ids)
    # فقط ۵۰۰ تای آخر رو نگه می‌داریم
    sent = list(sent)[-500:]
    save_json(SENT_NEWS_FILE, sent)
