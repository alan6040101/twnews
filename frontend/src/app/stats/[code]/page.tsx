"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ComposedChart, Bar, Line, XAxis, YAxis, Tooltip,
  ResponsiveContainer, CartesianGrid, Legend, Cell,
} from "recharts";
import { api } from "@/lib/api";
import Navbar from "@/components/Navbar";
import NewsCard from "@/components/NewsCard";

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  const news = payload.find((p: any) => p.dataKey === "news_count");
  const pct = payload.find((p: any) => p.dataKey === "change_pct");
  return (
    <div
      className="rounded-lg p-3 text-sm"
      style={{ background: "#1c2128", border: "1px solid #30363d", color: "#e6edf3" }}
    >
      <p className="font-medium mb-1">{label}</p>
      {news && <p style={{ color: "#58a6ff" }}>新聞 {news.value} 則</p>}
      {pct && (
        <p style={{ color: pct.value > 0 ? "#3fb950" : pct.value < 0 ? "#f85149" : "#8b949e" }}>
          漲跌 {pct.value > 0 ? "+" : ""}{pct.value?.toFixed(2) ?? "—"}%
        </p>
      )}
    </div>
  );
};

export default function StockDetailPage() {
  const { code } = useParams() as { code: string };
  const router = useRouter();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState<"chart" | "news">("chart");

  useEffect(() => {
    if (!code) return;
    setLoading(true);
    api
      .getStockDetail(code, 30)
      .then(setData)
      .finally(() => setLoading(false));
  }, [code]);

  if (loading) {
    return (
      <div className="min-h-screen" style={{ background: "var(--bg)" }}>
        <Navbar />
        <div className="flex justify-center py-40">
          <div className="w-10 h-10 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        </div>
      </div>
    );
  }

  if (!data) return null;

  // X axis 只顯示 MM/DD
  const chartData = (data.daily || []).map((d: any) => ({
    ...d,
    dateLabel: d.date.slice(5), // MM-DD
  }));

  const totalNews = (data.daily || []).reduce((s: number, d: any) => s + d.news_count, 0);

  return (
    <div className="min-h-screen" style={{ background: "var(--bg)" }}>
      <Navbar />
      <div className="max-w-5xl mx-auto px-4 py-6">
        {/* Back + header */}
        <button
          onClick={() => router.back()}
          className="text-sm mb-4 hover:text-blue-400 transition-colors"
          style={{ color: "var(--muted)" }}
        >
          ← 返回
        </button>
        <div className="flex items-end gap-3 mb-6">
          <h1 className="text-2xl font-bold" style={{ color: "var(--text)" }}>
            {data.name}
          </h1>
          <span className="text-xl font-mono text-blue-400 mb-0.5">{code}</span>
        </div>

        {/* Summary cards */}
        <div className="grid grid-cols-3 gap-3 mb-6">
          {[
            { label: "近 30 天新聞", value: `${totalNews} 則` },
            { label: "出現天數", value: `${data.daily?.length ?? 0} 天` },
            {
              label: "平均每天",
              value: data.daily?.length
                ? `${(totalNews / data.daily.length).toFixed(1)} 則`
                : "—",
            },
          ].map((c) => (
            <div
              key={c.label}
              className="rounded-xl p-4"
              style={{ background: "var(--surface)", border: "1px solid var(--border)" }}
            >
              <p className="text-xs mb-1" style={{ color: "var(--muted)" }}>{c.label}</p>
              <p className="text-xl font-semibold" style={{ color: "var(--text)" }}>{c.value}</p>
            </div>
          ))}
        </div>

        {/* Tabs */}
        <div className="flex gap-1 mb-4">
          {(["chart", "news"] as const).map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                tab === t ? "bg-blue-600 text-white" : "text-gray-400 hover:text-white hover:bg-white/5"
              }`}
            >
              {t === "chart" ? "📊 新聞 × 漲跌圖" : "📰 相關新聞"}
            </button>
          ))}
        </div>

        {tab === "chart" && (
          <div
            className="rounded-xl p-4"
            style={{ background: "var(--surface)", border: "1px solid var(--border)" }}
          >
            <p className="text-sm mb-4" style={{ color: "var(--muted)" }}>
              藍色長條 = 當日新聞數，折線 = 當日漲跌幅（%）
            </p>
            {chartData.length === 0 ? (
              <p className="text-center py-20" style={{ color: "var(--muted)" }}>
                暫無資料
              </p>
            ) : (
              <ResponsiveContainer width="100%" height={340}>
                <ComposedChart data={chartData} margin={{ left: -10, right: 20, bottom: 40 }}>
                  <CartesianGrid stroke="#21262d" strokeDasharray="3 3" />
                  <XAxis
                    dataKey="dateLabel"
                    tick={{ fill: "#8b949e", fontSize: 10 }}
                    angle={-45}
                    textAnchor="end"
                    interval={0}
                  />
                  <YAxis
                    yAxisId="left"
                    tick={{ fill: "#8b949e", fontSize: 11 }}
                    label={{ value: "則", fill: "#8b949e", angle: -90, position: "insideLeft", fontSize: 11 }}
                  />
                  <YAxis
                    yAxisId="right"
                    orientation="right"
                    tick={{ fill: "#8b949e", fontSize: 11 }}
                    tickFormatter={(v) => `${v}%`}
                  />
                  <Tooltip content={<CustomTooltip />} />
                  <Bar yAxisId="left" dataKey="news_count" name="新聞數" maxBarSize={30} radius={[3, 3, 0, 0]}>
                    {chartData.map((_: any, i: number) => (
                      <Cell key={i} fill="#388bfd60" />
                    ))}
                  </Bar>
                  <Line
                    yAxisId="right"
                    type="monotone"
                    dataKey="change_pct"
                    name="漲跌%"
                    stroke="#3fb950"
                    strokeWidth={2}
                    dot={(props: any) => {
                      const v = props.payload.change_pct;
                      const color = v > 0 ? "#3fb950" : v < 0 ? "#f85149" : "#8b949e";
                      return <circle key={props.key} cx={props.cx} cy={props.cy} r={3} fill={color} stroke="none" />;
                    }}
                    connectNulls
                  />
                </ComposedChart>
              </ResponsiveContainer>
            )}

            {/* Daily table */}
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr style={{ borderBottom: "1px solid var(--border)" }}>
                    {["日期", "新聞數", "漲跌幅"].map((h) => (
                      <th key={h} className="text-left pb-2 font-medium" style={{ color: "var(--muted)" }}>
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {[...chartData].reverse().map((d: any) => {
                    const pct = d.change_pct;
                    const pctClass = pct == null ? "change-flat" : pct > 0 ? "change-up" : pct < 0 ? "change-down" : "change-flat";
                    return (
                      <tr key={d.date} style={{ borderBottom: "1px solid #21262d" }}>
                        <td className="py-2" style={{ color: "var(--text)" }}>{d.date}</td>
                        <td className="py-2" style={{ color: "var(--text)" }}>{d.news_count}</td>
                        <td className={`py-2 font-mono ${pctClass}`}>
                          {pct != null ? `${pct > 0 ? "+" : ""}${pct.toFixed(2)}%` : "—"}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === "news" && (
          <div className="flex flex-col gap-3">
            {(data.recent_news || []).length === 0 ? (
              <p className="text-center py-20" style={{ color: "var(--muted)" }}>暫無新聞</p>
            ) : (
              (data.recent_news || []).map((n: any) => (
                <NewsCard key={n.id} item={{ ...n, stocks: [{ code, name: data.name }] }} />
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
}
