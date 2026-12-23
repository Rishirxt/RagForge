"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, CircleAlert, Database, FileText, Info, LoaderCircle } from "lucide-react";
import { checkBackendHealth } from "@/lib/api";

type ConnectionState = "loading" | "online" | "offline";

export default function SettingsPage() {
  const [status, setStatus] = useState<ConnectionState>("loading");

  useEffect(() => {
    void checkBackendHealth()
      .then((health) => setStatus(health.status === "healthy" ? "online" : "offline"))
      .catch(() => setStatus("offline"));
  }, []);

  return <div className="mx-auto max-w-5xl space-y-7 sm:space-y-9">
    <header><p className="mb-2 text-xs font-medium text-indigo-300">Workspace preferences</p><h1 className="text-2xl font-semibold tracking-tight text-white sm:text-3xl">Settings</h1><p className="mt-2 text-sm text-zinc-400">Connection status and supported file types.</p></header>

    <section className="overflow-hidden rounded-2xl border border-white/[0.075] bg-[#111319]">
      <div className="border-b border-white/[0.06] px-4 py-4 sm:px-5"><h2 className="text-sm font-semibold text-white">Service connection</h2><p className="mt-1 text-xs text-zinc-500">Checked through the application server.</p></div>
      <div className="flex flex-wrap items-center gap-3 px-4 py-4 sm:px-5"><span className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/[0.06] bg-white/[0.025] text-zinc-300"><Database size={17}/></span><div className="min-w-0 flex-1"><p className="text-sm font-medium text-zinc-200">RAGForge API</p><p className="mt-1 text-xs text-zinc-500">Document ingestion, retrieval and generation</p></div>{status === "loading" ? <span role="status" className="inline-flex items-center gap-2 text-xs text-zinc-400"><LoaderCircle size={14} className="animate-spin"/> Checking connection</span> : status === "online" ? <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-300/10 bg-emerald-300/[0.05] px-2.5 py-1.5 text-xs text-emerald-200"><CheckCircle2 size={14}/> Connected</span> : <span role="status" className="inline-flex items-center gap-1.5 rounded-full border border-rose-300/10 bg-rose-300/[0.05] px-2.5 py-1.5 text-xs text-rose-200"><CircleAlert size={14}/> Unavailable</span>}</div>
    </section>

    <section className="overflow-hidden rounded-2xl border border-white/[0.075] bg-[#111319]">
      <div className="border-b border-white/[0.06] px-4 py-4 sm:px-5"><h2 className="text-sm font-semibold text-white">Supported file types</h2><p className="mt-1 text-xs text-zinc-500">Processed by the existing document ingestion pipeline.</p></div>
      <div className="grid gap-2 p-4 sm:grid-cols-3 sm:p-5">{[{ name: "PDF", note: "Portable documents" }, { name: "TXT", note: "Plain text files" }, { name: "Markdown", note: "Structured notes" }].map((type) => <div key={type.name} className="flex items-center gap-3 rounded-xl border border-white/[0.055] bg-white/[0.015] p-3.5"><span className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/[0.035] text-zinc-300"><FileText size={16}/></span><div><p className="text-xs font-medium text-zinc-200">{type.name}</p><p className="mt-1 text-[11px] text-zinc-600">{type.note}</p></div></div>)}</div>
    </section>

    <div className="flex gap-3 rounded-xl border border-white/[0.065] bg-white/[0.015] p-4 text-xs leading-5 text-zinc-500"><Info size={15} className="mt-0.5 shrink-0 text-zinc-400"/><p>Database credentials and model provider keys are managed on the backend and are not exposed in this workspace.</p></div>
  </div>;
}
