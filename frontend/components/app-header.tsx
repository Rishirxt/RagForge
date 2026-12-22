"use client";

import { usePathname } from "next/navigation";

export function AppHeader() {
  const pathname = usePathname();
  const title = pathname === "/chat" ? "AI Chat" : pathname === "/" ? "Overview" : pathname.slice(1).replace(/^./, (letter) => letter.toUpperCase());
  return (
    <header className="flex h-[76px] items-center justify-between border-b border-white/[0.07] px-8">
      <div>
        <p className="text-sm font-medium text-white">{title}</p>
        <p className="mt-1 text-xs text-zinc-500">
          Welcome to your RAG engineering workspace
        </p>
      </div>

      <div className="h-8 w-8 rounded-full border border-indigo-400/30 bg-indigo-500/15" aria-label="RAGForge workspace" />
    </header>
  );
}
