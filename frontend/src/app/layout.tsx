import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "台股新聞追蹤器",
  description: "每日台股新聞整理與標的統計",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-TW">
      <body>{children}</body>
    </html>
  );
}
