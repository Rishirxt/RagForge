"use client";

import { usePathname } from "next/navigation";

export function AppHeader() {
  const pathname = usePathname();
  const page = pathname === "/chat"
    ? { title: "Chat", section: "Workspace" }
    : pathname === "/documents"
      ? { title: "Documents", section: "Knowledge base" }
      : pathname === "/evaluation"
        ? { title: "Evaluation", section: "Retrieval quality" }
        : pathname === "/settings"
          ? { title: "Settings", section: "Workspace" }
          : { title: "Overview", section: "Workspace" };
  return (
    <header className="flex h-16 items-center justify-between border-b border-white/[0.07] px-4 sm:h-[76px] sm:px-6 lg:px-8">
      <div>
        <p className="text-[10px] font-medium uppercase tracking-[0.12em] text-zinc-600">RAGForge <span className="px-1 text-zinc-700">/</span> {page.section}</p>
        <p className="mt-1 text-sm font-medium text-zinc-200">{page.title}</p>
      </div>

      <div className="hidden rounded-full border border-white/[0.07] bg-white/[0.02] px-3 py-1.5 sm:block"><span className="text-[11px] text-zinc-400">Personal workspace</span></div>
    </header>
  );
}
