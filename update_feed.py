import feedparser
import html
import json
import re
import time
import pathlib

# Список сайтов: (название, адрес RSS-ленты)
FEEDS = [
    ("StopGame",   "https://stopgame.ru/rss/news"),
    ("DTF",        "https://dtf.ru/games/rss"),
    ("Habr",       "https://habr.com/ru/rss/hubs/gamedev/rss/?fl=ru"),
    ("GoHa",       "https://www.goha.ru/rss/news"),
    ("PlayGround", "https://www.playground.ru/rss/news"),
    ("Игромания",  "https://www.igromania.ru/rss/news.xml"),
    ("Канобу",     "https://kanobu.ru/rss"),
    ("ГеймХаб",     "http://gamerrjournal.blogspot.com/feeds/posts/default?alt=rss"),
    ("GameMag",    "https://gamemag.ru/rss/feed"),
    ("Sports Кибер", "https://cyber.sports.ru/rss/topnews.xml"),
    ("Noob Club",  "https://www.noob-club.ru/rss2.xml"),
    ("Coop-Land",  "https://coop-land.ru/rss.xml"),
    ("Glass Cannon", "https://glasscannon.ru/feed"),
    ("Shazoo",     "https://shazoo.ru/feed/rss"),
    ("VGTimes",    "https://vgtimes.ru/rss.xml"),
]

def find_image(entry):
    # 1) media:content и media:thumbnail
    for key in ("media_content", "media_thumbnail"):
        for m in entry.get(key) or []:
            if m.get("url"):
                return m["url"]
    # 2) enclosure
    for enc in entry.get("enclosures", []):
        href = enc.get("href", "")
        if enc.get("type", "").startswith("image") or re.search(
                r"\.(jpe?g|png|webp|gif)(\?|$)", href, re.I):
            return href
    # 3) первая картинка внутри текста новости
    for key in ("content", "summary", "description"):
        val = entry.get(key)
        if isinstance(val, list):
            val = "".join(v.get("value", "") for v in val)
        if val:
            m = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', val, re.I)
            if m:
                return m.group(1)
    return None

def clean(text):
    text = re.sub(r"<[^>]+>", "", text or "")
    return html.unescape(text).strip()

def cut(text, n=180):
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "…"

items = []
for name, url in FEEDS:
    try:
        d = feedparser.parse(url, agent="Mozilla/5.0")
        for e in d.entries:
            pub = e.get("published_parsed")
            ts = int(time.mktime(pub)) if pub else 0
            items.append({
                "title":  clean(e.get("title", "")),
                "url":    e.get("link", ""),
                "source": name,
                "time":   ts,
                "image":  find_image(e),
                "text":   cut(clean(e.get("summary", "") or e.get("description", ""))),
            })
        print(f"{name}: {len(d.entries)} новостей")
    except Exception as err:
        print(f"{name}: ошибка — {err}")

items.sort(key=lambda x: x["time"], reverse=True)
feed = {
    "updated": int(time.time()),
    "items": items[:150],
}
pathlib.Path("feed.json").write_text(
    json.dumps(feed, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Готово: всего {len(feed['items'])} новостей")
