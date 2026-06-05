from fastapi import APIRouter, Query
from database import get_conn
from stock_lookup import get_stock_name, extract_stock_codes
from price_fetcher import ensure_price
from datetime import datetime, timedelta

router = APIRouter()


# ─── 新聞列表 ───────────────────────────────
@router.get("/news")
def get_news(
    date: str = Query(None, description="YYYY-MM-DD，不傳則今日"),
    stock_code: str = Query(None, description="篩選特定股票代號"),
    source: str = Query(None, description="篩選來源"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")

    conn = get_conn()
    offset = (page - 1) * page_size

    if stock_code:
        # 找含特定股票的新聞
        rows = conn.execute(
            """SELECT n.id, n.title, n.url, n.source, n.published_at
               FROM news n
               JOIN news_stocks ns ON n.id = ns.news_id
               WHERE ns.stock_code = ?
                 AND date(n.published_at) = ?
               ORDER BY n.published_at DESC
               LIMIT ? OFFSET ?""",
            (stock_code, date, page_size, offset)
        ).fetchall()
    else:
        where_source = "AND n.source = ?" if source else ""
        params = [date]
        if source:
            params.append(source)
        params += [page_size, offset]
        rows = conn.execute(
            f"""SELECT n.id, n.title, n.url, n.source, n.published_at
               FROM news n
               WHERE date(n.published_at) = ?
               {where_source}
               ORDER BY n.published_at DESC
               LIMIT ? OFFSET ?""",
            params
        ).fetchall()

    news_list = []
    for row in rows:
        # 找這則新聞的股票標的
        stocks = conn.execute(
            """SELECT ns.stock_code FROM news_stocks ns WHERE ns.news_id = ?""",
            (row["id"],)
        ).fetchall()
        stock_tags = []
        for s in stocks:
            name = get_stock_name(s["stock_code"])
            stock_tags.append({"code": s["stock_code"], "name": name or ""})
        news_list.append({
            "id": row["id"],
            "title": row["title"],
            "url": row["url"],
            "source": row["source"],
            "published_at": row["published_at"],
            "stocks": stock_tags,
        })

    conn.close()
    return {"date": date, "news": news_list, "count": len(news_list)}


# ─── 有資料的日期列表 ──────────────────────
@router.get("/news/dates")
def get_available_dates():
    conn = get_conn()
    rows = conn.execute(
        """SELECT DISTINCT date(published_at) as d FROM news ORDER BY d DESC LIMIT 60"""
    ).fetchall()
    conn.close()
    return {"dates": [r["d"] for r in rows]}


# ─── 近一個月標的統計 ─────────────────────
@router.get("/stats/stocks")
def get_stock_stats(days: int = Query(30, ge=1, le=90)):
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    conn = get_conn()

    rows = conn.execute(
        """SELECT ns.stock_code, COUNT(*) as cnt
           FROM news_stocks ns
           JOIN news n ON ns.news_id = n.id
           WHERE date(n.published_at) >= ?
           GROUP BY ns.stock_code
           ORDER BY cnt DESC
           LIMIT 50""",
        (since,)
    ).fetchall()
    conn.close()

    result = []
    for r in rows:
        code = r["stock_code"]
        name = get_stock_name(code)
        result.append({
            "code": code,
            "name": name or code,
            "count": r["cnt"],
        })
    return {"since": since, "stocks": result}


# ─── 單一標的近一個月出現日期 + 當日漲跌 ──
@router.get("/stats/stock/{code}")
def get_stock_detail(code: str, days: int = Query(30, ge=1, le=90)):
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    conn = get_conn()

    # 每天出現幾次新聞
    rows = conn.execute(
        """SELECT date(n.published_at) as d, COUNT(*) as cnt
           FROM news_stocks ns
           JOIN news n ON ns.news_id = n.id
           WHERE ns.stock_code = ?
             AND date(n.published_at) >= ?
           GROUP BY d
           ORDER BY d""",
        (code, since)
    ).fetchall()

    daily = []
    for r in rows:
        trade_date = r["d"]
        change_pct = ensure_price(code, trade_date)
        # 從 DB 再撈一次（ensure_price 可能剛寫進去）
        if change_pct is None:
            price_row = conn.execute(
                "SELECT change_pct FROM stock_price WHERE stock_code=? AND trade_date=?",
                (code, trade_date)
            ).fetchone()
            change_pct = price_row["change_pct"] if price_row else None
        daily.append({
            "date": trade_date,
            "news_count": r["cnt"],
            "change_pct": change_pct,
        })

    # 當天相關新聞
    news_rows = conn.execute(
        """SELECT n.id, n.title, n.url, n.source, n.published_at
           FROM news_stocks ns
           JOIN news n ON ns.news_id = n.id
           WHERE ns.stock_code = ?
             AND date(n.published_at) >= ?
           ORDER BY n.published_at DESC
           LIMIT 100""",
        (code, since)
    ).fetchall()
    conn.close()

    name = get_stock_name(code)
    return {
        "code": code,
        "name": name or code,
        "since": since,
        "daily": daily,
        "recent_news": [dict(r) for r in news_rows],
    }


# ─── 所有來源清單 ─────────────────────────
@router.get("/sources")
def get_sources():
    conn = get_conn()
    rows = conn.execute("SELECT DISTINCT source FROM news").fetchall()
    conn.close()
    return {"sources": [r["source"] for r in rows]}


# ─── 手動觸發爬蟲（管理用）────────────────
@router.post("/admin/crawl")
def trigger_crawl():
    from scheduler import crawl_job
    import threading
    t = threading.Thread(target=crawl_job)
    t.start()
    return {"status": "started"}
