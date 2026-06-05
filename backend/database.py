import sqlite3
import os

DB_PATH = os.environ.get("DB_PATH", "stock_news.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    # 新聞表
    c.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT UNIQUE NOT NULL,
            source TEXT NOT NULL,
            published_at TEXT NOT NULL,
            content TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    # 股票代號表（快取用）
    c.execute("""
        CREATE TABLE IF NOT EXISTS stock_info (
            code TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            updated_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    # 新聞與標的關聯表
    c.execute("""
        CREATE TABLE IF NOT EXISTS news_stocks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            news_id INTEGER NOT NULL,
            stock_code TEXT NOT NULL,
            FOREIGN KEY(news_id) REFERENCES news(id),
            UNIQUE(news_id, stock_code)
        )
    """)

    # 個股每日漲跌幅表
    c.execute("""
        CREATE TABLE IF NOT EXISTS stock_price (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            trade_date TEXT NOT NULL,
            change_pct REAL,
            close_price REAL,
            UNIQUE(stock_code, trade_date)
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] 初始化完成")
