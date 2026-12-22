"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { ArrowUp, BookOpen, Bot, ChevronDown, FileText, LoaderCircle, MessageSquare, RotateCcw, Sparkles, UserRound } from "lucide-react";
import { askQuestion, getDocuments, type DocumentRecord, type QueryResponse } from "@/lib/api";

type Turn = { id: number; question: string; result?: QueryResponse; error?: string };

const prompts = [
  "What are the key ideas in my documents?",
  "Summarize the main findings",
  "What should I know about the project?",
];

export default function ChatPage() {
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [pending, setPending] = useState(false);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [documentId, setDocumentId] = useState("");
  const nextId = useRef(0);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { void getDocuments().then(setDocuments).catch(() => undefined); }, []);

  async function submit(value: string) {
    const text = value.trim();
    if (!text || pending) return;
    const id = nextId.current++;
    setQuestion("");
    setTurns((current) => [...current, { id, question: text }]);
    setPending(true);
    try {
      const result = await askQuestion({ question: text, ...(documentId ? { document_id: documentId } : {}) });
      setTurns((current) => current.map((turn) => turn.id === id ? { ...turn, result } : turn));
    } catch (error) {
      setTurns((current) => current.map((turn) => turn.id === id ? { ...turn, error: error instanceof Error ? error.message : "Something went wrong. Please try again." } : turn));
    } finally {
      setPending(false);
      requestAnimationFrame(() => bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }));
    }
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submit(question);
  }

  return (
    <div className="mx-auto flex min-h-[calc(100vh-140px)] max-w-5xl flex-col">
      <header className="mb-7 flex items-start justify-between gap-4">
        <div>
          <div className="mb-2 flex items-center gap-2 text-xs font-medium uppercase tracking-[0.14em] text-indigo-300"><Sparkles size={14} /> RAG assistant</div>
          <h1 className="text-3xl font-semibold tracking-tight text-white">AI Chat</h1>
          <p className="mt-2 text-sm text-zinc-400">Ask questions about your indexed documents.</p>
        </div>
        <div className="flex items-center gap-2">{turns.length > 0 && <button type="button" onClick={() => setTurns([])} disabled={pending} className="inline-flex items-center gap-1.5 rounded-lg border border-white/[0.08] px-3 py-2 text-xs text-zinc-400 transition hover:text-white disabled:opacity-50"><RotateCcw size={13}/> Clear</button>}<div className="hidden items-center gap-2 rounded-full border border-white/[0.08] bg-white/[0.03] px-3 py-1.5 text-xs text-zinc-400 sm:flex"><span className="h-1.5 w-1.5 rounded-full bg-emerald-400" /> Grounded answers</div></div>
      </header>

      <section className="flex flex-1 flex-col overflow-hidden rounded-2xl border border-white/[0.08] bg-[#101218]">
        <div className="flex-1 space-y-7 overflow-y-auto p-5 sm:p-8">
          {turns.length === 0 ? (
            <div className="flex min-h-[410px] flex-col items-center justify-center text-center">
              <div className="mb-5 flex h-14 w-14 items-center justify-center rounded-2xl border border-indigo-400/20 bg-indigo-500/10"><MessageSquare size={25} className="text-indigo-300" /></div>
              <h2 className="text-xl font-semibold text-white">What would you like to know?</h2>
              <p className="mt-2 max-w-md text-sm leading-6 text-zinc-400">Ask a question and RAGForge will search your documents, then provide an answer with source references.</p>
              <div className="mt-8 grid w-full max-w-2xl gap-3 sm:grid-cols-3">
                {prompts.map((prompt) => <button key={prompt} type="button" onClick={() => void submit(prompt)} className="rounded-xl border border-white/[0.08] bg-white/[0.025] p-4 text-left text-sm text-zinc-300 transition hover:border-indigo-400/30 hover:bg-indigo-500/[0.06]">{prompt}<ArrowUp size={15} className="mt-3 rotate-45 text-zinc-500" /></button>)}
              </div>
            </div>
          ) : turns.map((turn) => (
            <article key={turn.id} className="space-y-5">
              <div className="ml-auto flex max-w-[90%] items-start gap-3 sm:max-w-[80%]">
                <div className="rounded-2xl rounded-tr-sm bg-indigo-500 px-4 py-3 text-sm leading-6 text-white">{turn.question}</div>
                <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white/[0.07]"><UserRound size={16} className="text-zinc-300" /></div>
              </div>
              <div className="flex items-start gap-3">
                <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-indigo-500/15"><Bot size={17} className="text-indigo-300" /></div>
                <div className="min-w-0 flex-1 pt-1">
                  {turn.result ? <>
                    <div className="whitespace-pre-wrap text-sm leading-7 text-zinc-200">{turn.result.answer}</div>
                    <div className="mt-5 border-t border-white/[0.07] pt-4">
                      <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-zinc-400"><BookOpen size={14} /> Sources <span className="font-normal normal-case tracking-normal text-zinc-500">{turn.result.included_count} of {turn.result.retrieved_count} retrieved</span></div>
                      {turn.result.sources.length ? <div className="grid gap-2 sm:grid-cols-2">{turn.result.sources.map((source, index) => <details key={`${source.source_id}-${source.chunk_id}`} className="group min-w-0 rounded-xl border border-white/[0.07] bg-white/[0.025] p-3"><summary className="flex cursor-pointer list-none items-start gap-3"><FileText size={16} className="mt-0.5 shrink-0 text-indigo-300"/><span className="min-w-0 flex-1"><span className="block text-xs font-medium text-zinc-200">{source.source_id || `Source ${index + 1}`}{source.page_number != null ? ` · Page ${source.page_number}` : ""}</span><span className="mt-1 block truncate text-[11px] text-zinc-500">{documents.find((document) => document.id === source.document_id)?.title ?? `Document ${source.document_id}`} · Chunk {source.chunk_index}</span></span><ChevronDown size={14} className="text-zinc-500 transition group-open:rotate-180"/></summary><div className="mt-3 border-t border-white/[0.06] pt-3 text-[11px] leading-5 text-zinc-500"><p>Document: {documents.find((document) => document.id === source.document_id)?.title ?? source.document_id}</p><p>Chunk ID: <span className="break-all">{source.chunk_id}</span></p></div></details>)}</div> : <p className="text-xs text-zinc-500">No source references were returned for this answer.</p>}
                      <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-zinc-500"><span>{turn.result.included_count} sources included</span><span>{turn.result.context_tokens.toLocaleString()} context tokens</span></div>
                    </div>
                  </> : turn.error ? <div role="alert" className="rounded-xl border border-rose-400/20 bg-rose-400/[0.06] p-4 text-sm text-rose-200"><p className="font-medium">Couldn’t get an answer</p><p className="mt-1 text-rose-200/75">{turn.error}</p><button type="button" onClick={() => { setTurns((current) => current.filter((item) => item.id !== turn.id)); void submit(turn.question); }} disabled={pending} className="mt-3 text-xs font-medium underline underline-offset-4 disabled:opacity-50">Try again</button></div> : <div className="flex items-center gap-2 py-2 text-sm text-zinc-400"><LoaderCircle size={16} className="animate-spin text-indigo-300" /> Searching documents and drafting an answer…</div>}
                </div>
              </div>
            </article>
          ))}
          <div ref={bottomRef} />
        </div>

        <form onSubmit={onSubmit} className="border-t border-white/[0.07] bg-[#0D0F14] p-4 sm:p-5">
          <label htmlFor="chat-question" className="sr-only">Ask a question</label>
          <div className="flex items-end gap-3 rounded-xl border border-white/[0.1] bg-[#15171F] p-2 pl-4 transition focus-within:border-indigo-400/40">
            <textarea id="chat-question" value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); void submit(question); } }} placeholder="Ask anything about your documents…" rows={1} maxLength={5000} disabled={pending} className="max-h-36 min-h-10 flex-1 resize-y bg-transparent py-2 text-sm leading-6 text-white outline-none placeholder:text-zinc-500 disabled:opacity-60" />
            <button type="submit" disabled={!question.trim() || pending} aria-label="Send question" className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-indigo-500 text-white transition hover:bg-indigo-400 disabled:cursor-not-allowed disabled:bg-white/[0.07] disabled:text-zinc-500">{pending ? <LoaderCircle size={17} className="animate-spin" /> : <ArrowUp size={18} />}</button>
          </div>
          <div className="mt-2 flex flex-wrap items-center justify-between gap-2"><p className="px-1 text-[11px] text-zinc-600">Enter to send · Shift + Enter for a new line</p><label className="flex items-center gap-2 text-[11px] text-zinc-500">Search in<select aria-label="Filter by document" value={documentId} onChange={(event) => setDocumentId(event.target.value)} disabled={pending} className="max-w-48 rounded-md border border-white/[0.08] bg-[#15171F] px-2 py-1 text-xs text-zinc-300 outline-none"><option value="">All documents</option>{documents.map((document) => <option key={document.id} value={document.id}>{document.title}</option>)}</select></label></div>
        </form>
      </section>
    </div>
  );
}
