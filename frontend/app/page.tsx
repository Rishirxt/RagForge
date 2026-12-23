"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Activity, ArrowRight, BarChart3, Files, Layers3, MessageSquare, Plus, Upload } from "lucide-react";
import { checkBackendHealth, getDashboard, type DashboardData } from "@/lib/api";

export default function Home() {
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [backendOnline, setBackendOnline] = useState(false);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    void Promise.all([getDashboard().catch(() => null), checkBackendHealth().catch(() => null)]).then(([data, health]) => {
      setDashboard(data);
      setBackendOnline(health?.status === "healthy");
      setLoaded(true);
    });
  }, []);

  const stats = [
    { title: "Documents", value: dashboard ? String(dashboard.total_documents) : loaded ? "—" : "…", caption: "In your knowledge base", icon: Files },
    { title: "Indexed chunks", value: dashboard ? String(dashboard.total_chunks) : loaded ? "—" : "…", caption: "Available to retrieval", icon: Layers3 },
    { title: "Backend", value: loaded ? backendOnline ? "Connected" : "Unavailable" : "Checking", caption: "API service status", icon: Activity, status: loaded ? backendOnline : undefined },
  ];

  return <div className="mx-auto max-w-6xl space-y-8 sm:space-y-10">
    <section className="flex flex-wrap items-end justify-between gap-5">
      <div><p className="mb-2 text-xs font-medium text-indigo-300">Workspace overview</p><h1 className="text-2xl font-semibold tracking-tight text-white sm:text-3xl">Your knowledge base</h1><p className="mt-2 max-w-xl text-sm leading-6 text-zinc-400">A clear view of the documents and retrieval index behind your RAG workspace.</p></div>
      <Link href="/documents" className="inline-flex min-h-10 items-center gap-2 rounded-lg bg-indigo-300 px-4 text-sm font-medium text-[#101116] transition hover:bg-indigo-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-200"><Plus size={16}/> Add documents</Link>
    </section>

    {loaded && !dashboard && <div role="alert" className="rounded-xl border border-amber-300/15 bg-amber-300/[0.04] px-4 py-3 text-sm text-amber-100/90">Couldn’t load workspace data. Check the backend connection and refresh.</div>}

    <section aria-label="Workspace status" className="grid gap-3 sm:grid-cols-3">
      {stats.map(({ title, value, caption, icon: Icon, status }) => <div key={title} className="rounded-xl border border-white/[0.075] bg-[#111319] p-4 sm:p-5"><div className="flex items-center justify-between"><p className="text-xs font-medium text-zinc-400">{title}</p><Icon size={16} className={status === undefined ? "text-zinc-500" : status ? "text-emerald-300" : "text-rose-300"}/></div><p className="mt-4 text-2xl font-semibold tracking-tight text-white">{value}</p><p className="mt-1 text-xs text-zinc-500">{caption}</p></div>)}
    </section>

    <section className="grid gap-5 lg:grid-cols-[1.35fr_0.85fr]">
      <div className="overflow-hidden rounded-2xl border border-white/[0.075] bg-[#111319]">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] px-4 py-4 sm:px-5"><div><h2 className="text-sm font-semibold text-white">Recently added</h2><p className="mt-1 text-xs text-zinc-500">The latest files in your library</p></div><Link href="/documents" className="inline-flex items-center gap-1.5 rounded-md px-2 py-1.5 text-xs text-zinc-400 transition hover:bg-white/[0.04] hover:text-white">Open library <ArrowRight size={13}/></Link></div>
        {dashboard?.recent_documents.length ? <div className="divide-y divide-white/[0.05]">{dashboard.recent_documents.map((document) => <div key={document.id} className="flex min-w-0 items-center gap-3 px-4 py-3.5 sm:px-5"><span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-white/[0.06] bg-white/[0.025] text-zinc-400"><Files size={16}/></span><div className="min-w-0 flex-1"><p className="truncate text-sm font-medium text-zinc-200">{document.title}</p><p className="mt-1 text-xs text-zinc-500">{document.file_type.toUpperCase()} <span className="px-1 text-zinc-700">·</span> {document.chunk_count} chunks</p></div><span className="hidden text-xs text-zinc-600 sm:block">{new Date(document.created_at).toLocaleDateString()}</span></div>)}</div> : <div className="px-5 py-12 text-center"><Files size={19} className="mx-auto mb-3 text-zinc-600"/><p className="text-sm font-medium text-zinc-300">{loaded ? "No documents yet" : "Loading library…"}</p><p className="mt-1 text-xs text-zinc-500">Add a document to start building your searchable knowledge base.</p></div>}
      </div>

      <div className="rounded-2xl border border-white/[0.075] bg-[#111319] p-4 sm:p-5"><h2 className="text-sm font-semibold text-white">Continue working</h2><p className="mt-1 text-xs text-zinc-500">Choose where to go next.</p><div className="mt-4 space-y-2">
        <QuickAction href="/documents" title="Manage documents" description="Add or remove indexed files" icon={Upload}/>
        <QuickAction href="/chat" title="Ask your documents" description="Get an answer with source references" icon={MessageSquare}/>
        <QuickAction href="/evaluation" title="Evaluate retrieval" description="Compare semantic, BM25 and hybrid search" icon={BarChart3}/>
      </div></div>
    </section>
  </div>;
}

function QuickAction({ href, title, description, icon: Icon }: { href: string; title: string; description: string; icon: typeof Upload }) {
  return <Link href={href} className="group flex min-h-[66px] items-center gap-3 rounded-xl border border-white/[0.06] px-3 py-2.5 transition hover:border-white/[0.12] hover:bg-white/[0.025] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-300"><span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-white/[0.04] text-zinc-300"><Icon size={16}/></span><span className="min-w-0 flex-1"><span className="block text-xs font-medium text-zinc-200">{title}</span><span className="mt-1 block truncate text-[11px] text-zinc-500">{description}</span></span><ArrowRight size={14} className="shrink-0 text-zinc-600 transition group-hover:translate-x-0.5 group-hover:text-zinc-300"/></Link>;
}
