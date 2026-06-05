"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import Navbar from "@/components/Navbar";
import NewsCard from "@/components/NewsCard";
import dayjs from "dayjs";

export default function HomePage() {
  const [dates, setDates] = useState<string[]>([]);
  const [selectedDate, setSelectedDate] = useState(dayjs().format("YYYY-MM-DD"));
  const [sources, setSources] = useState<string[]>([]);
  const [selectedSource, setSelectedSource] = useState("");
  const [news, setNews] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [crawling, setCrawling] = useState(false);

  useEffect(() => {
    api.getDates().then((d) => {
      setDates(d.dates || []);
      if (d.dates?.length) setSelectedDate(d.dates[0]);
    });
    api.getSources().then((d) => setSources(d.sources || []));
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .getNews(selectedDate, undefined, selectedSource || undefined)
      .then((d) => setNews(d.news || []))
      .finally(() => setLoading(false));
  }, [selectedDate, selectedSource]);

  const handleCrawl = async () => {
    setCrawling(true);
    await api.triggerCrawl();
    setTimeout(() => {
      setCrawling(false);
      window.location.reload();
    }, 3000);
  };

  return (
    <div className="min-h-screen" style={{ background: "var(--bg)" }}>
      <Navbar />
      <div className="max-w-4xl mx-auto px-4 py-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold" style={{ color: "var(--text)" }}>
            每日新聞
          </h1>
          <button
            onClick={handleCrawl}
            disabled={crawling}
            className="px-4 py-2 rounded-lg text-sm font-medium bg-green-800 hover:bg-green-700 text-green-100 disabled:opacity-50 transition-colors"
          >
            {crawling ? "爬取中..." : "🔄 立即更新"}
          </button>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap gap-3 mb-6">
          {/* Date picker */}
          <div className="flex items-center gap-2">
            <label className="text-sm" style={{ color: "var(--muted)" }}>日期</label>
            <select
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="text-sm px-3 py-1.5 rounded-lg border outline-none"
              style={{
                background: "var(--surface)",
                border: "1px solid var(--border)",
                color: "var(--text)",
              }}
            >
              {dates.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
              <option value={dayjs().format("YYYY-MM-DD")}>今天</option>
            </select>
          </div>

          {/* Source filter */}
          <div className="flex items-center gap-2">
            <label className="text-sm" style={{ color: "var(--muted)" }}>來源</label>
            <select
              value={selectedSource}
              onChange={(e) => setSelectedSource(e.target.value)}
              className="text-sm px-3 py-1.5 rounded-lg border outline-none"
              style={{
                background: "var(--surface)",
                border: "1px solid var(--border)",
                color: "var(--text)",
              }}
            >
              <option value="">全部</option>
              {sources.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
        </div>

        {/* News count */}
        <p className="text-sm mb-4" style={{ color: "var(--muted)" }}>
          {selectedDate} 共 {news.length} 則新聞
        </p>

        {/* News list */}
        {loading ? (
          <div className="flex justify-center py-20">
            <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : news.length === 0 ? (
          <div className="text-center py-20" style={{ color: "var(--muted)" }}>
            <p className="text-4xl mb-3">📭</p>
            <p>這天沒有新聞，點「立即更新」來抓取</p>
          </div>
        ) : (
          <div className="flex flex-col gap-3">
            {news.map((item) => (
              <NewsCard key={item.id} item={item} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
