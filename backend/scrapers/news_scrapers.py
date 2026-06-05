"""
四個新聞來源爬蟲：鉅亨網、Yahoo 股市、MoneyDJ、經濟日報
每個 scraper 回傳 list[dict]，格式統一：
  {title, url, source, published_at, content}
"""
import re
import time
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def _get(url, timeout=15):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r
    except Exception as e:
        print(f"[Scraper] GET 失敗 {url}: {e}")
        return None


# ─────────────────────────────────────────
# 1. 鉅亨網
# ─────────────────────────────────────────
def scrape_cnyes(keywords: list[str]) -> list[dict]:
    results = []
    for kw in keywords:
        url = f"https://news.cnyes.com/news/cat/tw_stock?keyword={kw}"
        r = _get(url)
        if not r:
            continue
        soup = BeautifulSoup(r.text, "lxml")
        cards = soup.select("div.news-item, li.news-item, article")
        for card in cards[:20]:
            a = card.find("a", href=True)
            title_el = card.find(["h3", "h2", "strong"])
            time_el = card.find("time")
            if not a or not title_el:
                continue
            href = a["href"]
            if not href.startswith("http"):
                href = "https://news.cnyes.com" + href
            pub = time_el.get("datetime", "") if time_el else ""
            if not pub:
                pub = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            results.append({
                "title": title_el.get_text(strip=True),
                "url": href,
                "source": "鉅亨網",
                "published_at": pub[:19].replace("T", " "),
                "content": title_el.get_text(strip=True),
            })
        time.sleep(1)
    return results


# ─────────────────────────────────────────
# 2. Yahoo 股市新聞（RSS）
# ─────────────────────────────────────────
def scrape_yahoo(keywords: list[str]) -> list[dict]:
    results = []
    for kw in keywords:
        url = f"https://tw.news.yahoo.com/rss/search?p={kw}+股票&count=30"
        r = _get(url)
        if not r:
            continue
        soup = BeautifulSoup(r.text, "xml")
        items = soup.find_all("item")
        for item in items[:20]:
            title = item.find("title")
            link = item.find("link")
            pubdate = item.find("pubDate")
            if not title or not link:
                continue
            # 解析 RFC 822 日期
            try:
                pub = datetime.strptime(
                    pubdate.text.strip(), "%a, %d %b %Y %H:%M:%S %z"
                ).strftime("%Y-%m-%d %H:%M:%S")
            except Exception:
                pub = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # link tag 在 rss 裡是文字節點的下個兄弟
            href = link.next_sibling
            if href is None:
                href = link.get_text(strip=True)
            else:
                href = str(href).strip()
            results.append({
                "title": title.get_text(strip=True),
                "url": href,
                "source": "Yahoo股市",
                "published_at": pub,
                "content": title.get_text(strip=True),
            })
        time.sleep(1)
    return results


# ─────────────────────────────────────────
# 3. MoneyDJ 新聞
# ─────────────────────────────────────────
def scrape_moneydj(keywords: list[str]) -> list[dict]:
    results = []
    for kw in keywords:
        url = f"https://www.moneydj.com/KMDJ/News/NewsViewer.aspx?a=&b=&c=&d={kw}"
        r = _get(url)
        if not r:
            continue
        soup = BeautifulSoup(r.text, "lxml")
        rows = soup.select("table.datalist tr, div.news-row, ul.newsList li")
        for row in rows[:20]:
            a = row.find("a", href=True)
            if not a:
                continue
            href = a["href"]
            if not href.startswith("http"):
                href = "https://www.moneydj.com" + href
            # 抓時間
            time_el = row.find(class_=re.compile(r"date|time"))
            if time_el:
                pub_text = time_el.get_text(strip=True)
                try:
                    if len(pub_text) == 10:  # YYYY/MM/DD
                        pub = datetime.strptime(pub_text, "%Y/%m/%d").strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        pub = pub_text[:19]
                except Exception:
                    pub = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            else:
                pub = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            title = a.get_text(strip=True)
            if not title:
                continue
            results.append({
                "title": title,
                "url": href,
                "source": "MoneyDJ",
                "published_at": pub,
                "content": title,
            })
        time.sleep(1)
    return results


# ─────────────────────────────────────────
# 4. 經濟日報（RSS）
# ─────────────────────────────────────────
def scrape_udn(keywords: list[str]) -> list[dict]:
    results = []
    RSS_URL = "https://money.udn.com/rssfeed/news/1001/5591?ch=money"
    r = _get(RSS_URL)
    if not r:
        return results
    soup = BeautifulSoup(r.text, "xml")
    items = soup.find_all("item")
    for item in items[:30]:
        title_el = item.find("title")
        link_el = item.find("link")
        pubdate_el = item.find("pubDate")
        if not title_el or not link_el:
            continue
        title = title_el.get_text(strip=True)
        # 只保留含關鍵字的新聞
        if not any(kw in title for kw in keywords):
            continue
        try:
            pub = datetime.strptime(
                pubdate_el.text.strip(), "%a, %d %b %Y %H:%M:%S %z"
            ).strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            pub = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        href = link_el.next_sibling
        if href is None:
            href = link_el.get_text(strip=True)
        else:
            href = str(href).strip()
        results.append({
            "title": title,
            "url": href,
            "source": "經濟日報",
            "published_at": pub,
            "content": title,
        })
    return results


# ─────────────────────────────────────────
# 統一入口
# ─────────────────────────────────────────
def scrape_all(keywords: list[str]) -> list[dict]:
    all_news = []
    print(f"[Scraper] 開始爬取，關鍵字：{keywords}")
    for fn, name in [
        (scrape_cnyes, "鉅亨"),
        (scrape_yahoo, "Yahoo"),
        (scrape_moneydj, "MoneyDJ"),
        (scrape_udn, "經濟日報"),
    ]:
        try:
            items = fn(keywords)
            print(f"[Scraper] {name} 抓到 {len(items)} 筆")
            all_news.extend(items)
        except Exception as e:
            print(f"[Scraper] {name} 失敗: {e}")
    # 去除重複 URL
    seen = set()
    unique = []
    for item in all_news:
        if item["url"] not in seen:
            seen.add(item["url"])
            unique.append(item)
    print(f"[Scraper] 去重後共 {len(unique)} 筆")
    return unique
