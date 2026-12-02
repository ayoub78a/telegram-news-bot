import requests
from datetime import datetime
import pytz
from deep_translator import GoogleTranslator
from storage import get_sent_news, mark_as_sent

translator = GoogleTranslator(source='auto', target='fa')

def translate_title(title: str) -> str:
    try:
        # اگر عنوان خیلی طولانی بود کوتاهش می‌کنیم
        if len(title) > 180:
            title = title[:180]
        return translator.translate(title)
    except Exception as e:
        print(f"خطا در ترجمه: {e}")
        return title

def get_news(limit=15, only_new=True):
    url = "https://cryptocurrency.cv/api/news"
    params = {
        "limit": limit * 2,  # بیشتر می‌گیریم تا بعد از فیلتر کافی باشه
        "category": "macro,bitcoin,defi,etf,institutional,tradfi"
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        sent = get_sent_news() if only_new else set()
        news_list = []
        new_ids = []

        for item in data.get("articles", []):
            news_id = item.get("link") or item.get("title")
            if only_new and news_id in sent:
                continue

            pub_date = item.get("pubDate", "")
            try:
                dt = datetime.fromisoformat(pub_date.replace("Z", "+00:00"))
                tehran = dt.astimezone(pytz.timezone("Asia/Tehran"))
                date_str = tehran.strftime("%Y/%m/%d - %H:%M")
            except:
                date_str = pub_date[:16]

            original_title = item.get("title", "بدون عنوان")
            translated_title = translate_title(original_title)

            news_list.append({
                "id": news_id,
                "title": translated_title,
                "original_title": original_title,
                "link": item.get("link", ""),
                "source": item.get("source", "نامشخص"),
                "date": date_str,
                "category": item.get("category", "")
            })
            new_ids.append(news_id)

            if len(news_list) >= limit:
                break

        if new_ids:
            mark_as_sent(new_ids)

        return news_list

    except Exception as e:
        print(f"خطا در گرفتن اخبار: {e}")
        return []

def format_news_message(news_list, is_daily=False):
    if not news_list:
        return "هیچ خبر جدیدی پیدا نشد."

    today = datetime.now(pytz.timezone("Asia/Tehran")).strftime("%Y/%m/%d")
    
    header = "📰 <b>اخبار مهم اقتصادی و کریپتو</b>\n"
    if is_daily:
        header += f"📅 گزارش روزانه — {today}\n\n"
    else:
        header += f"📅 {today}\n\n"

    message = header

    for i, news in enumerate(news_list, 1):
        message += f"<b>{i}. {news['title']}</b>\n"
        message += f"🏷 {news['source']} | 🕒 {news['date']}\n"
        message += f"<a href='{news['link']}'>مشاهده خبر</a>\n\n"

    message += "──────────────\n"
    message += "🤖 ربات اخبار اقتصادی و کریپتو"
n"
    message += "برای دریافت اخبار شخصی: /subscribe"

    return message
