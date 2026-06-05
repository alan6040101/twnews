"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import clsx from "clsx";

const NAV = [
  { href: "/", label: "每日新聞" },
  { href: "/stats", label: "標的統計" },
];

export default function Navbar() {
  const path = usePathname();
  return (
    <nav
      style={{ background: "var(--surface)", borderBottom: "1px solid var(--border)" }}
      className="sticky top-0 z-50"
    >
      <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 font-bold text-lg">
          <span className="text-2xl">📈</span>
          <span style={{ color: "var(--text)" }}>台股新聞追蹤</span>
        </Link>
        <div className="flex gap-1">
          {NAV.map((n) => (
            <Link
              key={n.href}
              href={n.href}
              className={clsx(
                "px-4 py-2 rounded-lg text-sm font-medium transition-colors",
                path === n.href
                  ? "bg-blue-600 text-white"
                  : "text-gray-400 hover:text-white hover:bg-white/5"
              )}
            >
              {n.label}
            </Link>
          ))}
        </div>
      </div>
    </nav>
  );
}
