"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BrainCircuit,
  LayoutDashboard,
  Files,
  MessageSquare,
  ChartNoAxesCombined,
  Settings,
} from "lucide-react";

const navigation = [
  {
    label: "Workspace",
    items: [
      { name: "Overview", href: "/", icon: LayoutDashboard },
      { name: "Documents", href: "/documents", icon: Files },
      { name: "AI Chat", href: "/chat", icon: MessageSquare },
      {
        name: "Evaluation",
        href: "/evaluation",
        icon: ChartNoAxesCombined,
      },
      { name: "Settings", href: "/settings", icon: Settings },
    ],
  },
];

export function AppSidebar() {
  const pathname = usePathname();
  return (
    <aside className="sticky top-0 flex h-screen w-[250px] shrink-0 flex-col border-r border-white/[0.07] bg-[#101116] max-md:fixed max-md:inset-x-0 max-md:bottom-0 max-md:top-auto max-md:z-50 max-md:h-16 max-md:w-full max-md:flex-row max-md:border-r-0 max-md:border-t">
      {/* Brand */}
      <div className="flex h-[76px] items-center gap-3 border-b border-white/[0.07] px-6 max-md:hidden">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-500">
          <BrainCircuit size={21} className="text-white" />
        </div>

        <div className="max-md:hidden">
          <h1 className="text-[17px] font-semibold tracking-tight text-white">
            RAGForge
          </h1>
          <p className="text-[10px] tracking-[0.16em] text-zinc-500">
            AI ENGINEERING
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav aria-label="Main navigation" className="flex-1 space-y-8 overflow-y-auto px-4 py-8 max-md:flex max-md:items-center max-md:justify-around max-md:space-y-0 max-md:overflow-visible max-md:px-1 max-md:py-0">
        {navigation.map((section) => (
          <div key={section.label} className="max-md:flex-1">
            <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[0.16em] text-zinc-500 max-md:hidden">
              {section.label}
            </p>

            <div className="space-y-1 max-md:flex max-md:justify-around max-md:space-y-0">
              {section.items.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;

                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    title={item.name}
                    aria-current={active ? "page" : undefined}
                    className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors max-md:flex-col max-md:gap-1 max-md:px-2 max-md:py-1.5 max-md:text-[10px] ${
                      active
                        ? "bg-indigo-500/10 text-indigo-400"
                        : "text-zinc-400 hover:bg-white/[0.04] hover:text-white"
                    }`}
                  >
                    <Icon size={18} />
                    <span>{item.name}</span>
                    {active && (
                      <span className="ml-auto h-1.5 w-1.5 rounded-full bg-indigo-400 max-md:hidden" />
                    )}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

    </aside>
  );
}
