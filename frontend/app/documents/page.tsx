"use client";

import { useEffect, useRef, useState } from "react";
import { AlertCircle, Check, FileText, LoaderCircle, Trash2, UploadCloud } from "lucide-react";
import { deleteDocument, getDocuments, uploadDocument, type DocumentRecord } from "@/lib/api";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [uploading, setUploading] = useState("");
  const [progress, setProgress] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  async function refresh() {
    setError("");
    try { setDocuments(await getDocuments()); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Couldn’t load documents."); }
    finally { setLoading(false); }
  }
  useEffect(() => {
    let active = true;
    void getDocuments().then((items) => { if (active) setDocuments(items); })
      .catch((cause: unknown) => { if (active) setError(cause instanceof Error ? cause.message : "Couldn’t load documents."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  async function onFiles(files: FileList | null) {
    if (!files?.length) return;
    for (const file of Array.from(files)) {
      setUploading(file.name); setProgress(0); setError("");
      try {
        await uploadDocument(file, setProgress);
        await refresh();
      } catch (cause) {
        setError(`${file.name}: ${cause instanceof Error ? cause.message : "Upload failed."}`);
      } finally { setUploading(""); }
    }
    if (inputRef.current) inputRef.current.value = "";
  }

  async function remove(document: DocumentRecord) {
    if (!window.confirm(`Delete “${document.title}” and its indexed chunks?`)) return;
    try { await deleteDocument(document.id); setDocuments((current) => current.filter((item) => item.id !== document.id)); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Couldn’t delete document."); }
  }

  return <div className="mx-auto max-w-6xl space-y-7">
    <header><p className="mb-2 text-xs font-medium uppercase tracking-[0.16em] text-indigo-300">KNOWLEDGE BASE</p><h1 className="text-3xl font-semibold tracking-tight text-white">Documents</h1><p className="mt-2 text-sm text-zinc-400">Manage the files that power retrieval and AI answers.</p></header>
    <input ref={inputRef} type="file" accept=".pdf,.txt,.md,application/pdf,text/plain,text/markdown" multiple className="hidden" onChange={(event) => void onFiles(event.target.files)} />
    <button type="button" onClick={() => inputRef.current?.click()} disabled={Boolean(uploading)} onDragOver={(event) => event.preventDefault()} onDrop={(event) => { event.preventDefault(); void onFiles(event.dataTransfer.files); }} className="flex w-full flex-col items-center rounded-2xl border border-dashed border-indigo-400/25 bg-indigo-500/[0.035] px-5 py-10 text-center transition hover:border-indigo-400/50 hover:bg-indigo-500/[0.06] disabled:opacity-60"><span className="mb-3 rounded-xl bg-indigo-500/10 p-3 text-indigo-300">{uploading ? <LoaderCircle size={22} className="animate-spin"/> : <UploadCloud size={22}/>}</span><span className="text-sm font-medium text-white">{uploading ? `Processing ${uploading}` : "Drop files here or browse"}</span><span className="mt-1 text-xs text-zinc-500">PDF, TXT or Markdown · files are chunked and embedded after upload</span>{uploading && <span className="mt-4 h-1.5 w-full max-w-sm overflow-hidden rounded-full bg-white/10"><span className="block h-full rounded-full bg-indigo-400 transition-all" style={{ width: `${progress}%` }}/></span>}</button>
    {error && <div role="alert" className="flex items-start gap-2 rounded-xl border border-rose-400/20 bg-rose-400/[0.06] p-4 text-sm text-rose-200"><AlertCircle size={16} className="mt-0.5 shrink-0"/>{error}</div>}
    <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#111319]"><div className="flex items-center justify-between border-b border-white/[0.07] px-5 py-4"><div><h2 className="text-sm font-semibold text-white">Indexed documents</h2><p className="mt-1 text-xs text-zinc-500">{documents.length} {documents.length === 1 ? "document" : "documents"}</p></div><button onClick={() => void refresh()} className="text-xs text-indigo-300 hover:text-indigo-200">Refresh</button></div>
      {loading ? <div className="flex items-center justify-center gap-2 p-12 text-sm text-zinc-400"><LoaderCircle size={16} className="animate-spin"/> Loading documents…</div> : documents.length ? <div className="divide-y divide-white/[0.06]">{documents.map((document) => <div key={document.id} className="flex flex-wrap items-center gap-3 px-5 py-4"><span className="rounded-lg bg-indigo-500/10 p-2.5 text-indigo-300"><FileText size={18}/></span><div className="min-w-0 flex-1"><p className="truncate text-sm font-medium text-zinc-100">{document.title}</p><p className="mt-1 text-xs text-zinc-500">{document.file_type.toUpperCase()} · {(document.size_bytes / 1024).toFixed(1)} KB · {document.chunk_count} chunks · {new Date(document.created_at).toLocaleString()}</p></div><span className="inline-flex items-center gap-1 rounded-full bg-emerald-400/[0.08] px-2.5 py-1 text-[11px] text-emerald-300"><Check size={12}/> Indexed</span><button onClick={() => void remove(document)} aria-label={`Delete ${document.title}`} className="rounded-lg p-2 text-zinc-500 transition hover:bg-rose-400/10 hover:text-rose-300"><Trash2 size={16}/></button></div>)}</div> : <div className="px-5 py-14 text-center"><FileText size={22} className="mx-auto mb-3 text-zinc-600"/><p className="text-sm font-medium text-zinc-300">No documents indexed</p><p className="mt-1 text-xs text-zinc-500">Upload a PDF, TXT or Markdown file to get started.</p></div>}</section>
  </div>;
}
