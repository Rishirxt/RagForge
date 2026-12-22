"use client";

import { useState } from "react";
import { Activity, BarChart3, Clock3, LoaderCircle, Play, Target } from "lucide-react";
import { runEvaluation, type EvaluationData } from "@/lib/api";

const labels: Record<string, string> = { semantic: "Semantic", bm25: "BM25", hybrid: "Hybrid" };
const metrics = [
  { key: "precision_at_k", label: "Precision@K" },
  { key: "recall_at_k", label: "Recall@K" },
  { key: "mrr", label: "Mean reciprocal rank" },
  { key: "hit_rate_at_k", label: "Hit rate@K" },
] as const;

export default function EvaluationPage() {
  const [result, setResult] = useState<EvaluationData | null>(null);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  async function run() {
    setRunning(true); setError("");
    try { setResult(await runEvaluation()); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Evaluation failed."); }
    finally { setRunning(false); }
  }
  return <div className="mx-auto max-w-6xl space-y-7">
    <header className="flex flex-wrap items-end justify-between gap-4"><div><p className="mb-2 text-xs font-medium uppercase tracking-[0.16em] text-indigo-300">RAG QUALITY</p><h1 className="text-3xl font-semibold tracking-tight text-white">Retrieval evaluation</h1><p className="mt-2 text-sm text-zinc-400">Run the project benchmark against semantic, BM25 and hybrid retrieval.</p></div><button onClick={() => void run()} disabled={running} className="inline-flex items-center gap-2 rounded-lg bg-indigo-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-400 disabled:opacity-60">{running ? <LoaderCircle size={16} className="animate-spin"/> : <Play size={15}/>} {running ? "Evaluating…" : "Run evaluation"}</button></header>
    <div className="rounded-xl border border-white/[0.08] bg-[#111319] p-4 text-xs leading-5 text-zinc-400"><span className="font-medium text-zinc-200">Benchmark dataset:</span> the configured evaluation dataset with known relevant chunk IDs. Results use the current indexed corpus. If those IDs are absent, the API reports that the benchmark cannot run against this database.</div>
    {error && <div role="alert" className="rounded-xl border border-amber-400/20 bg-amber-400/[0.06] p-4 text-sm text-amber-200">{error}</div>}
    {running && <div className="rounded-xl border border-white/[0.07] bg-[#111319] p-8 text-center"><LoaderCircle className="mx-auto animate-spin text-indigo-300"/><p className="mt-3 text-sm text-zinc-400">Running the benchmark for each retriever…</p></div>}
    {!result && !running && <div className="flex min-h-64 flex-col items-center justify-center rounded-2xl border border-dashed border-white/[0.1] text-center"><span className="rounded-xl bg-indigo-500/10 p-3 text-indigo-300"><BarChart3 size={22}/></span><h2 className="mt-4 text-sm font-medium text-white">No evaluation run yet</h2><p className="mt-1 max-w-sm text-xs leading-5 text-zinc-500">Run the benchmark to see measured retrieval quality and timing.</p></div>}
    {result && <><section className="grid gap-4 sm:grid-cols-3"><div className="rounded-xl border border-white/[0.07] bg-[#12141B] p-5"><p className="flex items-center gap-2 text-xs text-zinc-400"><Target size={15} className="text-indigo-300"/> Dataset queries</p><p className="mt-3 text-2xl font-semibold text-white">{result.dataset_size}</p><p className="mt-1 text-xs text-zinc-500">{result.repetitions} repetition{result.repetitions === 1 ? "" : "s"} · K={result.top_k}</p></div><div className="rounded-xl border border-white/[0.07] bg-[#12141B] p-5"><p className="flex items-center gap-2 text-xs text-zinc-400"><Clock3 size={15} className="text-indigo-300"/> Total duration</p><p className="mt-3 text-2xl font-semibold text-white">{result.duration_seconds.toFixed(2)}s</p><p className="mt-1 text-xs text-zinc-500">Measured by the API</p></div><div className="rounded-xl border border-white/[0.07] bg-[#12141B] p-5"><p className="flex items-center gap-2 text-xs text-zinc-400"><Activity size={15} className="text-indigo-300"/> Retrievers</p><p className="mt-3 text-2xl font-semibold text-white">{Object.keys(result.results).length}</p><p className="mt-1 text-xs text-zinc-500">Semantic, BM25, hybrid</p></div></section>
      <section className="overflow-x-auto rounded-2xl border border-white/[0.08] bg-[#111319]"><div className="border-b border-white/[0.07] px-5 py-4"><h2 className="text-sm font-semibold text-white">Retrieval comparison</h2><p className="mt-1 text-xs text-zinc-500">Higher scores indicate better retrieval quality.</p></div><table className="w-full min-w-[700px] text-left text-sm"><thead className="bg-white/[0.025] text-xs text-zinc-500"><tr><th className="px-5 py-3 font-medium">Retriever</th>{metrics.map((metric) => <th key={metric.key} className="px-4 py-3 font-medium">{metric.label}</th>)}<th className="px-4 py-3 font-medium">Time / run</th></tr></thead><tbody className="divide-y divide-white/[0.06]">{Object.entries(result.results).map(([name, values]) => <tr key={name}><td className="px-5 py-4 font-medium text-zinc-200">{labels[name] ?? name}</td>{metrics.map((metric) => <td key={metric.key} className="px-4 py-4 tabular-nums text-zinc-300">{values[metric.key].toFixed(3)}</td>)}<td className="px-4 py-4 tabular-nums text-zinc-400">{values.duration_seconds.toFixed(3)}s <span className="text-xs text-zinc-600">± {values.duration_std_seconds.toFixed(3)}</span></td></tr>)}</tbody></table></section></>}
  </div>;
}
