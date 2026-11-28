"""WEB-001 - RSS news updater with language and related-image extraction."""
import json, re, html, sys, urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from xml.etree import ElementTree as ET

PER_FEED = 12
NS = {"media": "http://search.yahoo.com/mrss/", "content": "http://purl.org/rss/1.0/modules/content/"}

def clean(text, limit=220):
    text = html.unescape(re.sub(r"<[^>]+>", "", text or "")).strip()
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "..."

def image_from_item(it):
    # Prefer publisher-provided RSS media/enclosure images.
    for el in it.findall("media:content", NS) + it.findall("media:thumbnail", NS):
        url = (el.attrib.get("url") or "").strip()
        if url and re.match(r"^https?://", url):
            return url
    for el in it.findall("enclosure"):
        url = (el.attrib.get("url") or "").strip()
        typ = (el.attrib.get("type") or "").lower()
        if url and (typ.startswith("image/") or re.search(r"\.(jpg|jpeg|png|webp)(\?|$)", url, re.I)):
            return url
    raw = it.findtext("description") or it.findtext("content:encoded", namespaces=NS) or ""
    m = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', raw, re.I)
    return html.unescape(m.group(1)) if m else ""

def parse_date(s):
    try:
        return parsedate_to_datetime(s).astimezone(timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "WEB-001-news-reader/2.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return ET.fromstring(r.read())

def main():
    feeds = json.load(open("feeds.json", encoding="utf-8"))
    out, seen = [], set()
    for category, items in feeds.items():
        for f in items:
            try:
                root = fetch(f["url"])
            except Exception as e:
                print(f"skip {f['source']}: {e}", file=sys.stderr)
                continue
            count = 0
            for it in root.iter("item"):
                link = (it.findtext("link") or "").strip()
                title = clean(it.findtext("title"), 160)
                if not link or not title or link in seen:
                    continue
                seen.add(link)
                out.append({
                    "title": title,
                    "summary": clean(it.findtext("description")),
                    "link": link,
                    "source": f["source"],
                    "category": category,
                    "language": f.get("language", "en"),
                    "published": parse_date(it.findtext("pubDate")),
                    "image": image_from_item(it)
                })
                count += 1
                if count >= PER_FEED:
                    break
    out.sort(key=lambda x: x["published"], reverse=True)
    json.dump({"updated": datetime.now(timezone.utc).isoformat(), "stories": out},
              open("news.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"wrote {len(out)} stories")

if __name__ == "__main__":
    main()
