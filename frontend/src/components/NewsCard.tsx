"use client";
import { useRouter } from "next/navigation";

interface Stock { code: string; name: string }
interface NewsItem {
  id: number;
  title: string;
  url: string;
  source: string;
  published_at: string;
  stocks: Stock[];
}

const SOURCE_COLOR: Record<string, string> = {
  "鉅亨網": "bg-orange-900/40 text-orange-300 border-orange-800/50",
  "Yahoo股市": "bg-purple-900/40 text-purple-300 border-purple-800/50",
  "MoneyDJ": "bg-cyan-900/40 text-cyan-300 border-cyan-800/50",
  "經濟日報": "bg-yellow-900/40 text-yellow-300 border-yellow-800/50",
};

export default function NewsCard({ item }: { item: NewsItem }) {
  const router = useRouter();
  const time = item.published_at.slice(11, 16); // HH:MM
  const srcClass =
    SOURCE_COLOR[item.source] ||
    "bg-gray-800 text-gray-300 border-gray-700";

  return (
    <div
      style={{ background: "var(--surface)", border: "1px solid var(--border)" }}
      className="rounded-xl p-4 hover:border-blue-800 transition-colors group"
    >
      <div className="flex items-start justify-between gap-3 mb-2">
        <a
          href={item.url}
          target="_blank"
          rel="noopener noreferrer"
          className="font-medium leading-snug text-sm group-hover:text-blue-400 transition-colors"
          style={{ color: "var(--text)" }}
        >
          {item.title}
        </a>
        <span className="text-xs shrink-0" style={{ color: "var(--muted)" }}>
          {time}
        </span>
      </div>
      <div className="flex items-center flex-wrap gap-2 mt-2">
        <span
          className={`inline-flex text-xs px-2 py-0.5 rounded border ${srcClass}`}
        >
          {item.source}
        </span>
        {item.stocks.map((s) => (
          <button
            key={s.code}
            className="stock-tag"
            onClick={() => router.push(`/stats/${s.code}`)}
          >
            {s.code} {s.name}
          </button>
        ))}
      </div>
    </div>
  );
}
