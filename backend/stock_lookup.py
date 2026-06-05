import re
import requests
from database import get_conn

# 台股代號 regex：4~6 位數字，前面不能是數字（避免抓到年份、電話）
STOCK_CODE_RE = re.compile(r'(?<!\d)(\d{4,6})(?!\d)')

_stock_dict: dict[str, str] = {}


def load_stock_dict() -> dict[str, str]:
    """從本地 DB 載入，若無則去 TWSE/TPEX 拉取"""
    global _stock_dict
    conn = get_conn()
    rows = conn.execute("SELECT code, name FROM stock_info").fetchall()
    conn.close()
    if rows:
        _stock_dict = {r["code"]: r["name"] for r in rows}
        print(f"[Stock] 從 DB 載入 {len(_stock_dict)} 筆股票資料")
        return _stock_dict
    return fetch_and_cache_stock_list()


def fetch_and_cache_stock_list() -> dict[str, str]:
    """從 TWSE + TPEX 下載全部股票清單並存入 DB"""
    global _stock_dict
    result = {}

    # 上市（TWSE）
    try:
        url = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
        r = requests.get(url, timeout=10)
        for item in r.json():
            code = item.get("Code", "").strip()
            name = item.get("Name", "").strip()
            if code and name:
                result[code] = name
        print(f"[Stock] TWSE 載入 {len(result)} 筆")
    except Exception as e:
        print(f"[Stock] TWSE 失敗: {e}")

    # 上櫃（TPEX）
    try:
        url = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes"
        r = requests.get(url, timeout=10)
        for item in r.json():
            code = item.get("SecuritiesCompanyCode", "").strip()
            name = item.get("CompanyName", "").strip()
            if code and name and code not in result:
                result[code] = name
        print(f"[Stock] TPEX 載入後共 {len(result)} 筆")
    except Exception as e:
        print(f"[Stock] TPEX 失敗: {e}")

    # 存入 DB
    if result:
        conn = get_conn()
        conn.executemany(
            "INSERT OR REPLACE INTO stock_info(code, name) VALUES(?,?)",
            list(result.items())
        )
        conn.commit()
        conn.close()

    _stock_dict = result
    return result


def extract_stock_codes(text: str) -> list[dict]:
    """從文字中找出所有有效的台股代號，回傳 [{code, name}]"""
    if not _stock_dict:
        load_stock_dict()
    found = {}
    for m in STOCK_CODE_RE.finditer(text):
        code = m.group(1)
        if code in _stock_dict:
            found[code] = _stock_dict[code]
    return [{"code": k, "name": v} for k, v in found.items()]


def get_stock_name(code: str) -> str | None:
    if not _stock_dict:
        load_stock_dict()
    return _stock_dict.get(code)
