const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch(path: string, opts?: RequestInit) {
  const res = await fetch(`${BASE}/api${path}`, {
    next: { revalidate: 60 },
    ...opts,
  });
  if (!res.ok) throw new Error(`API error ${res.status}`);
  return res.json();
}

export const api = {
  getNews: (date?: string, stockCode?: string, source?: string, page = 1) => {
    const params = new URLSearchParams();
    if (date) params.set("date", date);
    if (stockCode) params.set("stock_code", stockCode);
    if (source) params.set("source", source);
    params.set("page", String(page));
    return apiFetch(`/news?${params}`);
  },

  getDates: () => apiFetch("/news/dates"),

  getStockStats: (days = 30) => apiFetch(`/stats/stocks?days=${days}`),

  getStockDetail: (code: string, days = 30) =>
    apiFetch(`/stats/stock/${code}?days=${days}`),

  getSources: () => apiFetch("/sources"),

  triggerCrawl: () =>
    apiFetch("/admin/crawl", { method: "POST", next: undefined }),
};
