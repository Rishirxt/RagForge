"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, CircleAlert, Database, FileText, Info, LoaderCircle } from "lucide-react";
import { checkBackendHealth } from "@/lib/api";

export default function SettingsPage() {
  const [status, setStatus] = useState<"loading" | "online" | "offline">("loading");
  useEffect(() => { void checkBackendHealth().then((health) => setStatus(health.status === "healthy" ? "online" : "offline")).catch(() => setStatus("offline")); }, []);
  return <div className="mx-auto max-w-4xl space-y-7"><header><p className="mb-2 text-xs font-medium uppercase tracking-[0.16em] text-indigo-300">WORKSPACE</p><h1 className="text-3xl font-semibold tracking-tight text-white">Settings</h1><p className="mt-2 text-sm text-zinc-400">Connection and platform information.</p></header>
    <section className="rounded-2xl border border-white/[0.08] bg-[#111319]"><div className="border-b border-white/[0.07] px-5 py-4"><h2 className="text-sm font-semibold text-white">Backend connection</h2><p className="mt-1 text-xs text-zinc-500">Status is checked through the application server.</p></div><div className="flex items-center gap-3 p-5"><span className="rounded-lg bg-white/[0.04] p-2.5 text-indigo-300"><Database size={18}/></span><div className="flex-1"><p className="text-sm font-medium text-zinc-200">FastAPI service</p><p className="mt-1 text-xs text-zinc-500">Health endpoint</p></div>{status === "loading" ? <LoaderCircle size={16} className="animate-spin text-zinc-400"/> : status === "online" ? <span className="flex items-center gap-1.5 text-xs text-emerald-300"><CheckCircle2 size={15}/> Connected</span> : <span className="flex items-center gap-1.5 text-xs text-rose-300"><CircleAlert size={15}/> Unavailable</span>}</div></section>
    <section className="rounded-2xl border border-white/[0.08] bg-[#111319]"><div className="border-b border-white/[0.07] px-5 py-4"><h2 className="text-sm font-semibold text-white">Supported documents</h2><p className="mt-1 text-xs text-zinc-500">Files are processed by the existing ingestion pipeline.</p></div><div className="grid gap-3 p-5 sm:grid-cols-3">{["PDF", "TXT", "Markdown"].map((type) => <div key={type} className="flex items-center gap-2 rounded-lg border border-white/[0.06] bg-white/[0.02] p-3 text-xs text-zinc-300"><FileText size={15} className="text-indigo-300"/>{type}</div>)}</div></section>
    <div className="flex gap-3 rounded-xl border border-indigo-400/10 bg-indigo-500/[0.035] p-4 text-xs leading-5 text-zinc-400"><Info size={16} className="mt-0.5 shrink-0 text-indigo-300"/><p>Database credentials and model provider keys stay on the backend and are not exposed in this settings screen. Runtime configuration is managed with the backend environment.</p></div>
  </div>;
}
