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
    ],
  },
];

export function AppSidebar() {
  const pathname = usePathname();
  return (
    <aside className="sticky top-0 flex h-screen w-[250px] shrink-0 flex-col border-r border-white/[0.07] bg-[#101116] max-md:w-[68px]">
      {/* Brand */}
      <div className="flex h-[76px] items-center gap-3 border-b border-white/[0.07] px-6 max-md:justify-center max-md:px-0">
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
      <nav className="flex-1 space-y-8 overflow-y-auto px-4 py-8 max-md:px-2">
        {navigation.map((section) => (
          <div key={section.label}>
            <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[0.16em] text-zinc-500 max-md:hidden">
              {section.label}
            </p>

            <div className="space-y-1">
              {section.items.map((item) => {
                const Icon = item.icon;
                const active = pathname === item.href;

                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    title={item.name}
                    className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors max-md:justify-center max-md:px-0 ${
                      active
                        ? "bg-indigo-500/10 text-indigo-400"
                        : "text-zinc-400 hover:bg-white/[0.04] hover:text-white"
                    }`}
                  >
                    <Icon size={18} />
                    <span className="max-md:hidden">{item.name}</span>
                    {active && (
                      <span className="ml-auto h-1.5 w-1.5 rounded-full bg-indigo-400" />
                    )}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* Bottom section */}
      <div className="border-t border-white/[0.07] p-4 max-md:px-2">
        <Link
          href="/settings"
          title="Settings"
          className="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-zinc-400 transition-colors hover:bg-white/[0.04] hover:text-white max-md:justify-center max-md:px-0"
        >
          <Settings size={18} />
          <span className="max-md:hidden">Settings</span>
        </Link>

        <div className="mt-4 flex items-center gap-3 rounded-lg bg-white/[0.03] p-3 max-md:hidden">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-500/15 text-sm font-semibold text-indigo-300">
            RF
          </div>
          <div>
            <p className="text-sm font-medium text-white">RAGForge</p>
            <p className="text-xs text-zinc-500">Developer workspace</p>
          </div>
        </div>
      </div>
    </aside>
  );
}
