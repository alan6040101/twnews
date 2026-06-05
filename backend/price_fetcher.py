import requests
from datetime import datetime, timedelta
from database import get_conn


def fetch_price_change(stock_code: str, date_str: str) -> float | None:
    """
    抓指定股票在指定日期（YYYY-MM-DD）的漲跌幅（%）
    使用 TWSE openAPI，抓該月的每日收盤資料
    """
    try:
        # TWSE 需要 YYYYMMDD 格式，傳該月第一天即可拿到整月資料
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        ym = dt.strftime("%Y%m01")
        url = (
            f"https://www.twse.com.tw/exchangeReport/STOCK_DAY"
            f"?response=json&date={ym}&stockNo={stock_code}"
        )
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        data = r.json()
        if data.get("stat") != "OK":
            return None

        target = dt.strftime("%Y/%m/%d")
        for row in data.get("data", []):
            if row[0] == target:
                # row[6] = 漲跌價差，row[8] = 收盤價
                close = float(row[6].replace(",", "").replace("+", ""))
                close_price = float(row[8].replace(",", ""))
                prev_close = close_price - close
                pct = round(close / prev_close * 100, 2) if prev_close else 0.0
                return pct
    except Exception as e:
        print(f"[Price] {stock_code} {date_str} 失敗: {e}")
    return None


def save_price(stock_code: str, trade_date: str, change_pct: float, close_price: float):
    conn = get_conn()
    conn.execute(
        """INSERT OR REPLACE INTO stock_price(stock_code, trade_date, change_pct, close_price)
           VALUES(?,?,?,?)""",
        (stock_code, trade_date, change_pct, close_price)
    )
    conn.commit()
    conn.close()


def ensure_price(stock_code: str, trade_date: str):
    """確保 DB 中有這筆漲跌資料，沒有才去抓"""
    conn = get_conn()
    row = conn.execute(
        "SELECT change_pct FROM stock_price WHERE stock_code=? AND trade_date=?",
        (stock_code, trade_date)
    ).fetchone()
    conn.close()
    if row:
        return row["change_pct"]

    pct = fetch_price_change(stock_code, trade_date)
    if pct is not None:
        # 這裡 close_price 簡化先存 0，有需要再擴充
        save_price(stock_code, trade_date, pct, 0.0)
    return pct
