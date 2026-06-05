from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from database import get_conn
from scrapers.news_scrapers import scrape_all
from stock_lookup import extract_stock_codes, load_stock_dict
import os

# 從環境變數讀關鍵字，預設值為常見台股熱詞
DEFAULT_KEYWORDS = [
    "台積電", "輝達", "AI", "半導體", "台股",
    "聯發科", "鴻海", "記憶體", "電動車", "伺服器"
]


def get_keywords() -> list[str]:
    raw = os.environ.get("KEYWORDS", "")
    if raw:
        return [k.strip() for k in raw.split(",") if k.strip()]
    return DEFAULT_KEYWORDS


def save_news_and_stocks(items: list[dict]):
    conn = get_conn()
    saved = 0
    for item in items:
        try:
            cur = conn.execute(
                """INSERT OR IGNORE INTO news(title, url, source, published_at, content)
                   VALUES(?,?,?,?,?)""",
                (item["title"], item["url"], item["source"],
                 item["published_at"], item.get("content", ""))
            )
            if cur.lastrowid and cur.rowcount:
                news_id = cur.lastrowid
                # 從標題+內容抽取股票代號
                text = (item["title"] + " " + item.get("content", ""))
                stocks = extract_stock_codes(text)
                for s in stocks:
                    conn.execute(
                        "INSERT OR IGNORE INTO news_stocks(news_id, stock_code) VALUES(?,?)",
                        (news_id, s["code"])
                    )
                saved += 1
        except Exception as e:
            print(f"[Scheduler] 儲存失敗: {e}")
    conn.commit()
    conn.close()
    print(f"[Scheduler] 新增 {saved} 筆新聞")


def crawl_job():
    print("[Scheduler] 開始定時爬取任務...")
    keywords = get_keywords()
    items = scrape_all(keywords)
    save_news_and_stocks(items)
    print("[Scheduler] 任務完成")


def start_scheduler():
    # 先確認股票字典已載入
    load_stock_dict()

    scheduler = BackgroundScheduler(timezone="Asia/Taipei")
    # 每天早上 8:30、12:00、收盤後 14:30 各跑一次
    for hour, minute in [(8, 30), (12, 0), (14, 30)]:
        scheduler.add_job(
            crawl_job,
            CronTrigger(hour=hour, minute=minute, timezone="Asia/Taipei"),
            id=f"crawl_{hour}_{minute}",
            replace_existing=True,
        )
    scheduler.start()
    print("[Scheduler] 排程啟動，每天 08:30 / 12:00 / 14:30 執行")
    # 啟動時立刻跑一次
    crawl_job()
    return scheduler
