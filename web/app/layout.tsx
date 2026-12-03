import type { Metadata } from "next";
import { SiteHeader } from "@/components/site-header";
import "./globals.css";
export const metadata: Metadata = {
  title: {
    default: "Germany Life Agent — 독일 생활 정보 안내",
    template: "%s · Germany Life Agent",
  },
  description:
    "독일의 주거·임대 정보를 한국어로 확인하고 공식 출처를 살펴보세요.",
};
export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ko">
      <body className="flex min-h-dvh flex-col">
        <a
          href="#main"
          className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-white focus:p-4"
        >
          본문으로 건너뛰기
        </a>
        <SiteHeader />
        {children}
      </body>
    </html>
  );
}
