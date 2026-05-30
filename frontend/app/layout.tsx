import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "极享AI口播智能体",
  description: "用指定声音与主持人形象生成口播视频"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
