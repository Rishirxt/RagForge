"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Activity, ArrowRight, Files, Layers3, MessageSquare, Plus, Upload } from "lucide-react";
import { checkBackendHealth, getDashboard, type DashboardData } from "@/lib/api";

export default function Home() {
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [backendOnline, setBackendOnline] = useState(false);
  const [loaded, setLoaded] = useState(false);
  useEffect(() => {
    void Promise.all([getDashboard().catch(() => null), checkBackendHealth().catch(() => null)]).then(([data, health]) => {
      setDashboard(data); setBackendOnline(health?.status === "healthy"); setLoaded(true);
    });
  }, []);
  const stats = [
    { title: "Documents", value: dashboard ? String(dashboard.total_documents) : loaded ? "Unavailable" : "—", caption: "Indexed in your workspace", icon: Files },
    { title: "Chunks", value: dashboard ? String(dashboard.total_chunks) : loaded ? "Unavailable" : "—", caption: "Available for retrieval", icon: Layers3 },
    { title: "Queries", value: "Not tracked", caption: "Query history is not persisted", icon: MessageSquare },
    { title: "Backend", value: loaded ? backendOnline ? "Online" : "Offline" : "Checking…", caption: backendOnline ? "FastAPI connected" : "Connection status", icon: Activity },
  ];
  return <div className="space-y-8">
    <section className="flex flex-wrap items-end justify-between gap-5"><div><p className="mb-2 text-xs font-medium uppercase tracking-[0.16em] text-indigo-300">YOUR WORKSPACE</p><h1 className="text-3xl font-semibold tracking-tight text-white">Overview</h1><p className="mt-2 text-sm text-zinc-400">Your documents, retrieval index and AI workspace at a glance.</p></div><Link href="/documents" className="inline-flex items-center gap-2 rounded-lg bg-indigo-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-400"><Plus size={16}/> Add a document</Link></section>
    {loaded && !dashboard && <div role="alert" className="rounded-xl border border-amber-400/20 bg-amber-400/[0.06] px-4 py-3 text-sm text-amber-200">Couldn’t load workspace data. Check the backend connection and refresh.</div>}
    <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{stats.map(({ title, value, caption, icon: Icon }) => <div key={title} className="rounded-xl border border-white/[0.07] bg-[#12141B] p-5"><div className="flex items-center justify-between text-sm text-zinc-400">{title}<span className="rounded-lg bg-indigo-500/10 p-2 text-indigo-300"><Icon size={17}/></span></div><p className="mt-5 text-2xl font-semibold text-white">{value}</p><p className="mt-1 text-xs text-zinc-500">{caption}</p></div>)}</section>
    <section className="grid gap-5 xl:grid-cols-[1.35fr_1fr]"><div className="rounded-xl border border-white/[0.07] bg-[#12141B] p-6"><div className="flex items-center justify-between"><div><h2 className="font-semibold text-white">Recent documents</h2><p className="mt-1 text-xs text-zinc-500">Latest files added to your knowledge base</p></div><Link href="/documents" className="text-xs text-indigo-300 hover:text-indigo-200">View all <ArrowRight className="ml-1 inline" size={13}/></Link></div>{dashboard?.recent_documents.length ? <div className="mt-5 divide-y divide-white/[0.06]">{dashboard.recent_documents.map((document) => <div key={document.id} className="flex items-center gap-3 py-3"><div className="rounded-lg bg-white/[0.04] p-2 text-zinc-400"><Files size={16}/></div><div className="min-w-0 flex-1"><p className="truncate text-sm font-medium text-zinc-200">{document.title}</p><p className="mt-0.5 text-xs text-zinc-500">{document.file_type.toUpperCase()} · {document.chunk_count} chunks</p></div><span className="text-xs text-zinc-500">{new Date(document.created_at).toLocaleDateString()}</span></div>)}</div> : <div className="mt-5 rounded-lg border border-dashed border-white/10 py-10 text-center"><p className="text-sm text-zinc-300">{loaded ? "No recent documents" : "Loading documents…"}</p><p className="mt-1 text-xs text-zinc-500">Upload a file to start building your knowledge base.</p></div>}</div>
      <div className="rounded-xl border border-white/[0.07] bg-[#12141B] p-6"><h2 className="font-semibold text-white">Quick actions</h2><p className="mt-1 text-xs text-zinc-500">Continue working with your RAG pipeline</p><div className="mt-5 space-y-3"><Link href="/documents" className="group flex items-center gap-3 rounded-lg border border-white/[0.07] p-4 transition hover:border-indigo-500/30"><span className="rounded-lg bg-indigo-500/10 p-2.5 text-indigo-300"><Upload size={17}/></span><span className="flex-1"><span className="block text-sm font-medium text-white">Upload document</span><span className="mt-1 block text-xs text-zinc-500">PDF, TXT or Markdown</span></span><ArrowRight size={15} className="text-zinc-500 group-hover:text-indigo-300"/></Link><Link href="/chat" className="group flex items-center gap-3 rounded-lg border border-white/[0.07] p-4 transition hover:border-indigo-500/30"><span className="rounded-lg bg-indigo-500/10 p-2.5 text-indigo-300"><MessageSquare size={17}/></span><span className="flex-1"><span className="block text-sm font-medium text-white">Ask your documents</span><span className="mt-1 block text-xs text-zinc-500">Get grounded answers with sources</span></span><ArrowRight size={15} className="text-zinc-500 group-hover:text-indigo-300"/></Link></div></div></section>
  </div>;
}
