import Link from "next/link";
import { Compass } from "lucide-react";
export function SiteHeader() {
  return (
    <header className="sticky top-0 z-20 flex h-14 items-center bg-[var(--background)] px-4 sm:px-6">
      <Link
        href="/"
        className="flex items-center gap-2"
        aria-label="Germany Life Agent 홈"
      >
        <span className="flex size-8 items-center justify-center rounded-xl bg-slate-900 text-white">
          <Compass size={18} />
        </span>
        <span className="text-sm font-semibold tracking-tight">
          Germany Life Agent
        </span>
      </Link>
    </header>
  );
}
