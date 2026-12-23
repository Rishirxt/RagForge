"use client";

import { useMemo, useState } from "react";
import { Activity, AlertCircle, BarChart3, Clock3, LoaderCircle, Play, Target } from "lucide-react";
import { runEvaluation, type EvaluationData } from "@/lib/api";

const names: Record<string, string> = { semantic: "Semantic", bm25: "BM25", hybrid: "Hybrid" };
const colors: Record<string, string> = { semantic: "bg-sky-400", bm25: "bg-violet-400", hybrid: "bg-indigo-400" };
const metrics = [
  { key: "precision_at_k", label: "Precision@K", spread: "precision_at_k_std" },
  { key: "recall_at_k", label: "Recall@K", spread: "recall_at_k_std" },
  { key: "mrr", label: "MRR", spread: "mrr_std" },
  { key: "hit_rate_at_k", label: "Hit Rate@K", spread: "hit_rate_at_k_std" },
] as const;

function Card({ label, value, note, icon: Icon }: { label: string; value: string; note: string; icon: typeof Target }) {
  return <div className="rounded-xl border border-white/[0.07] bg-[#12141B] p-4 sm:p-5"><p className="flex items-center gap-2 text-xs text-zinc-400"><Icon size={15} className="text-indigo-300"/>{label}</p><p className="mt-3 text-2xl font-semibold tabular-nums text-white">{value}</p><p className="mt-1 text-xs text-zinc-500">{note}</p></div>;
}

export default function EvaluationPage() {
  const [result, setResult] = useState<EvaluationData | null>(null);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  const [topK, setTopK] = useState(3);
  const [repetitions, setRepetitions] = useState(1);
  const best = useMemo(() => {
    if (!result) return null;
    return Object.entries(result.results).sort((a, b) => b[1].mrr - a[1].mrr)[0];
  }, [result]);

  async function run() {
    setRunning(true); setError("");
    try { setResult(await runEvaluation(topK, repetitions)); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Evaluation failed."); }
    finally { setRunning(false); }
  }

  const retrieverRows = result ? Object.entries(result.results) : [];
  return <div className="mx-auto max-w-6xl space-y-6 sm:space-y-7">
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div><p className="mb-2 text-xs font-medium uppercase tracking-[0.16em] text-indigo-300">RAG QUALITY</p><h1 className="text-2xl font-semibold tracking-tight text-white sm:text-3xl">Retrieval evaluation</h1><p className="mt-2 max-w-2xl text-sm leading-6 text-zinc-400">Compare retrieval quality against the same reviewed questions and judgments.</p></div>
    </header>

    <section aria-label="Benchmark configuration" className="flex flex-wrap items-end gap-3 rounded-2xl border border-white/[0.08] bg-[#111319] p-4 sm:p-5">
      <label className="grid gap-1.5 text-xs text-zinc-400">Results per query (K)<select value={topK} onChange={(event) => setTopK(Number(event.target.value))} className="min-h-10 rounded-lg border border-white/10 bg-[#171922] px-3 text-sm text-zinc-100 outline-none focus-visible:ring-2 focus-visible:ring-indigo-400">{[1, 3, 5, 10, 20].map((value) => <option key={value} value={value}>{value}</option>)}</select></label>
      <label className="grid gap-1.5 text-xs text-zinc-400">Repetitions<select value={repetitions} onChange={(event) => setRepetitions(Number(event.target.value))} className="min-h-10 rounded-lg border border-white/10 bg-[#171922] px-3 text-sm text-zinc-100 outline-none focus-visible:ring-2 focus-visible:ring-indigo-400">{[1, 2, 3, 5].map((value) => <option key={value} value={value}>{value}</option>)}</select></label>
      <button onClick={() => void run()} disabled={running} className="inline-flex min-h-10 items-center justify-center gap-2 rounded-lg bg-indigo-500 px-4 text-sm font-medium text-white transition hover:bg-indigo-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-300 disabled:cursor-wait disabled:opacity-60">{running ? <LoaderCircle size={16} className="animate-spin"/> : <Play size={15}/>} {running ? "Running benchmark…" : "Run evaluation"}</button>
      <p className="ml-auto max-w-md text-xs leading-5 text-zinc-500">Precision divides by requested K; recall uses all reviewed relevant passages. MRR and hit rate are averaged across questions.</p>
    </section>

    <section className="rounded-xl border border-white/[0.07] bg-[#111319] px-4 py-3 text-xs leading-5 text-zinc-400 sm:px-5"><span className="font-medium text-zinc-200">Benchmark dataset</span><span className="mx-2 text-zinc-600">·</span>{result ? <>{result.dataset_version} · {result.dataset_size} questions · {result.judgment_count} reviewed evidence judgments</> : "Versioned human-reviewed questions and evidence passages are resolved against the current indexed corpus."}</section>
    {error && <div role="alert" className="flex gap-3 rounded-xl border border-amber-400/20 bg-amber-400/[0.06] p-4 text-sm text-amber-100"><AlertCircle size={18} className="mt-0.5 shrink-0"/><div><p className="font-medium">Evaluation could not complete</p><p className="mt-1 whitespace-pre-wrap text-amber-200/80">{error}</p></div></div>}
    {running && <div role="status" className="rounded-2xl border border-white/[0.07] bg-[#111319] p-10 text-center"><LoaderCircle className="mx-auto animate-spin text-indigo-300"/><p className="mt-3 text-sm text-zinc-300">Running semantic, BM25 and hybrid retrieval…</p><p className="mt-1 text-xs text-zinc-500">Each retriever uses the same questions, judgments and K.</p></div>}
    {!result && !running && <div className="flex min-h-64 flex-col items-center justify-center rounded-2xl border border-dashed border-white/[0.1] px-5 text-center"><span className="rounded-xl bg-indigo-500/10 p-3 text-indigo-300"><BarChart3 size={22}/></span><h2 className="mt-4 text-sm font-medium text-white">Ready to run a benchmark</h2><p className="mt-1 max-w-sm text-xs leading-5 text-zinc-500">Configure K and repetitions, then run against your current indexed corpus.</p></div>}

    {result && !running && <>
      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Card label="Best MRR" value={best ? names[best[0]] ?? best[0] : "—"} note={best ? `${best[1].mrr.toFixed(3)} mean reciprocal rank` : "No results"} icon={Target}/>
        <Card label="Dataset questions" value={String(result.dataset_size)} note={`${result.judgment_count} reviewed evidence passages`} icon={BarChart3}/>
        <Card label="Mean retrieval latency" value={`${(Math.min(...retrieverRows.map(([, row]) => row.latency_mean_seconds)) * 1000).toFixed(1)} ms`} note="Fastest mean query latency" icon={Clock3}/>
        <Card label="Total run time" value={`${result.duration_seconds.toFixed(2)} s`} note={`${result.repetitions} repetition${result.repetitions === 1 ? "" : "s"} · K=${result.top_k}`} icon={Activity}/>
      </section>

      <section className="grid gap-4 xl:grid-cols-2">
        {metrics.map((metric) => {
          const max = Math.max(...retrieverRows.map(([, row]) => row[metric.key]), 0.01);
          return <div key={metric.key} className="rounded-2xl border border-white/[0.08] bg-[#111319] p-4 sm:p-5"><h2 className="text-sm font-semibold text-white">{metric.label} comparison</h2><p className="mt-1 text-xs text-zinc-500">Mean over {result.dataset_size * result.repetitions} query runs · bars reflect measured API results</p><div className="mt-5 space-y-4">{retrieverRows.map(([name, row]) => <div key={name}><div className="mb-1.5 flex justify-between gap-3 text-xs"><span className="text-zinc-300">{names[name] ?? name}</span><span className="tabular-nums text-zinc-400">{row[metric.key].toFixed(3)} <span className="text-zinc-600">± {row[metric.spread].toFixed(3)}</span></span></div><div className="h-2 overflow-hidden rounded-full bg-white/[0.06]" role="img" aria-label={`${names[name] ?? name}: ${row[metric.key].toFixed(3)} ${metric.label}`}><div className={`h-full rounded-full ${colors[name] ?? "bg-indigo-400"}`} style={{ width: `${Math.max(0, Math.min(100, row[metric.key] / max * 100))}%` }}/></div></div>)}</div></div>;
        })}
      </section>

      <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#111319]"><div className="px-4 py-4 sm:px-5"><h2 className="text-sm font-semibold text-white">Retriever summary</h2><p className="mt-1 text-xs text-zinc-500">Mean and population standard deviation across question runs. Latency is per query.</p></div><div className="overflow-x-auto"><table className="w-full min-w-[760px] text-left text-sm"><thead className="bg-white/[0.025] text-xs text-zinc-500"><tr><th className="px-5 py-3">Retriever</th>{metrics.map((metric) => <th key={metric.key} className="px-4 py-3">{metric.label}</th>)}<th className="px-4 py-3">Latency mean ± SD</th></tr></thead><tbody className="divide-y divide-white/[0.06]">{retrieverRows.map(([name, row]) => <tr key={name} className="hover:bg-white/[0.02]"><td className="px-5 py-3.5 font-medium text-zinc-200">{names[name] ?? name}{best?.[0] === name && <span className="ml-2 rounded-full bg-indigo-400/10 px-2 py-0.5 text-[10px] text-indigo-300">Best MRR</span>}</td>{metrics.map((metric) => <td key={metric.key} className="px-4 py-3.5 tabular-nums text-zinc-300">{row[metric.key].toFixed(3)} <span className="text-xs text-zinc-600">± {row[metric.spread].toFixed(3)}</span></td>)}<td className="px-4 py-3.5 tabular-nums text-zinc-300">{(row.latency_mean_seconds * 1000).toFixed(1)} ± {(row.latency_std_seconds * 1000).toFixed(1)} ms</td></tr>)}</tbody></table></div></section>

      <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#111319]"><div className="px-4 py-4 sm:px-5"><h2 className="text-sm font-semibold text-white">Per-query results</h2><p className="mt-1 text-xs text-zinc-500">Last repetition · expand a row to inspect expected passages, retrieved chunks and any error.</p></div><div className="space-y-2 px-3 pb-4 sm:px-4">{result.results.semantic.per_query.map((query, index) => <details key={`${query.query}-${index}`} className="group rounded-xl border border-white/[0.06] bg-white/[0.02]">
        <summary className="flex cursor-pointer list-none flex-wrap items-center gap-x-4 gap-y-2 px-3 py-3 text-xs sm:px-4"><span className="min-w-[220px] flex-1 text-sm text-zinc-200">{query.query}</span><span className="text-zinc-500">P {query.precision.toFixed(2)}</span><span className="text-zinc-500">R {query.recall.toFixed(2)}</span><span className="text-zinc-500">RR {query.rr.toFixed(2)}</span><span className="text-zinc-500">{(query.latency_seconds * 1000).toFixed(1)} ms</span><span className={query.failed ? "text-rose-300" : "text-emerald-300"}>{query.error ? "Error" : query.hit_rate ? "Hit" : "Miss"}</span></summary>
        <div className="grid gap-4 border-t border-white/[0.06] px-3 py-3 text-xs sm:grid-cols-2 sm:px-4"><div><p className="mb-1.5 font-medium text-zinc-400">Retriever results</p>{retrieverRows.map(([name, row]) => { const item = row.per_query[index]; return <p key={name} className="py-1 text-zinc-500">{names[name]} · P {item?.precision.toFixed(2) ?? "—"} · R {item?.recall.toFixed(2) ?? "—"} · RR {item?.rr.toFixed(2) ?? "—"}</p>; })}</div><div><p className="mb-1.5 font-medium text-zinc-400">Reviewed relevant chunk IDs</p><p className="break-all leading-5 text-zinc-500">{query.expected.join(", ") || "None"}</p></div><div className="sm:col-span-2"><p className="mb-1.5 font-medium text-zinc-400">Semantic retrieved passages</p>{query.results.length ? <div className="space-y-2">{query.results.map((passage, passageIndex) => <div key={`${passage.chunk_id}-${passageIndex}`} className="rounded-lg border border-white/[0.05] bg-black/10 p-3"><p className="break-all text-[10px] text-zinc-600">Rank {passageIndex + 1} · {passage.chunk_id}{query.expected.includes(passage.chunk_id) ? <span className="ml-2 text-emerald-300">Reviewed relevant</span> : null}</p><p className="mt-1.5 whitespace-pre-wrap leading-5 text-zinc-400">{passage.text}</p></div>)}</div> : <p className="text-zinc-500">No chunks returned.</p>}{query.error && <p className="mt-2 text-rose-300">{query.error}</p>}</div></div>
      </details>)}</div></section>

      <section className="rounded-2xl border border-rose-400/15 bg-rose-400/[0.035] p-4 sm:p-5"><h2 className="text-sm font-semibold text-white">Failed-query inspection</h2><p className="mt-1 text-xs text-zinc-500">A query is failed when retrieval errors or no reviewed relevant chunk appears in its top K.</p><div className="mt-3 space-y-2">{retrieverRows.map(([name, row]) => <div key={name} className="rounded-xl border border-white/[0.06] bg-[#111319] p-3"><p className="text-xs font-medium text-zinc-300">{names[name]} · {row.failed_queries.length} failed</p>{row.failed_queries.length ? row.failed_queries.map((item, index) => <p key={`${item.query}-${index}`} className="mt-2 text-xs leading-5 text-zinc-500">{item.query}{item.error ? ` — ${item.error}` : " — no relevant chunk in top K"}</p>) : <p className="mt-1 text-xs text-emerald-300/80">All questions returned a reviewed relevant chunk.</p>}</div>)}</div></section>
    </>}
  </div>;
}
