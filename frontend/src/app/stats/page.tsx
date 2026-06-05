"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { api } from "@/lib/api";
import Navbar from "@/components/Navbar";

export default function StatsPage() {
  const [stocks, setStocks] = useState<any[]>([]);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  useEffect(() => {
    setLoading(true);
    api
      .getStockStats(days)
      .then((d) => setStocks(d.stocks || []))
      .finally(() => setLoading(false));
  }, [days]);

  const top20 = stocks.slice(0, 20);

  return (
    <div className="min-h-screen" style={{ background: "var(--bg)" }}>
      <Navbar />
      <div className="max-w-5xl mx-auto px-4 py-6">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold" style={{ color: "var(--text)" }}>
            標的統計
          </h1>
          <select
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
            className="text-sm px-3 py-1.5 rounded-lg border outline-none"
            style={{
              background: "var(--surface)",
              border: "1px solid var(--border)",
              color: "var(--text)",
            }}
          >
            <option value={7}>近 7 天</option>
            <option value={14}>近 14 天</option>
            <option value={30}>近 30 天</option>
          </select>
        </div>

        {loading ? (
          <div className="flex justify-center py-20">
            <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : (
          <>
            {/* Bar chart */}
            <div
              className="rounded-xl p-4 mb-6"
              style={{ background: "var(--surface)", border: "1px solid var(--border)" }}
            >
              <p className="text-sm mb-4" style={{ color: "var(--muted)" }}>
                近 {days} 天新聞出現次數 Top 20
              </p>
              <ResponsiveContainer width="100%" height={280}>
                <BarChart
                  data={top20}
                  margin={{ top: 0, right: 10, left: -20, bottom: 60 }}
                >
                  <XAxis
                    dataKey="code"
                    tick={{ fill: "#8b949e", fontSize: 11 }}
                    angle={-45}
                    textAnchor="end"
                  />
                  <YAxis tick={{ fill: "#8b949e", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      background: "#161b22",
                      border: "1px solid #30363d",
                      borderRadius: 8,
                      color: "#e6edf3",
                    }}
                    formatter={(v: any, _: any, props: any) => [
                      `${v} 則`,
                      `${props.payload.code} ${props.payload.name}`,
                    ]}
                  />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]} maxBarSize={40}>
                    {top20.map((_, i) => (
                      <Cell
                        key={i}
                        fill={i < 3 ? "#58a6ff" : i < 10 ? "#388bfd60" : "#21262d"}
                        cursor="pointer"
                        onClick={() => router.push(`/stats/${top20[i].code}`)}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Table */}
            <div
              className="rounded-xl overflow-hidden"
              style={{ border: "1px solid var(--border)" }}
            >
              <table className="w-full text-sm">
                <thead style={{ background: "var(--surface)" }}>
                  <tr>
                    {["排名", "代號", "名稱", "出現次數", ""].map((h) => (
                      <th
                        key={h}
                        className="text-left px-4 py-3 font-medium"
                        style={{ color: "var(--muted)", borderBottom: "1px solid var(--border)" }}
                      >
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {stocks.map((s, i) => (
                    <tr
                      key={s.code}
                      className="hover:bg-white/5 cursor-pointer transition-colors"
                      onClick={() => router.push(`/stats/${s.code}`)}
                      style={{ borderBottom: "1px solid var(--border)" }}
                    >
                      <td className="px-4 py-3" style={{ color: "var(--muted)" }}>
                        {i < 3 ? ["🥇", "🥈", "🥉"][i] : i + 1}
                      </td>
                      <td className="px-4 py-3 font-mono text-blue-400">{s.code}</td>
                      <td className="px-4 py-3" style={{ color: "var(--text)" }}>{s.name}</td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div
                            className="h-2 rounded-full bg-blue-600"
                            style={{
                              width: `${Math.max(4, (s.count / (stocks[0]?.count || 1)) * 120)}px`,
                            }}
                          />
                          <span style={{ color: "var(--text)" }}>{s.count}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <span className="text-xs px-2 py-1 rounded bg-blue-900/30 text-blue-400">
                          查看 →
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
