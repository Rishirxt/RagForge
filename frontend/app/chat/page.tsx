"use client";

import { type FormEvent, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowDown,
  ArrowUp,
  BookOpen,
  Bot,
  ChevronDown,
  FileText,
  LoaderCircle,
  MessageSquare,
  Plus,
  Search,
  Sparkles,
  UserRound,
} from "lucide-react";
import { askQuestion, getDocuments, type DocumentRecord, type QueryResponse } from "@/lib/api";

type Turn = { id: number; question: string; result?: QueryResponse; error?: string };

const prompts = [
  "What topics are covered in my documents?",
  "Summarize the most important points",
  "Where should I start reading?",
];

export default function ChatPage() {
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [pending, setPending] = useState(false);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [documentId, setDocumentId] = useState("");
  const [searchText, setSearchText] = useState("");
  const [showLatest, setShowLatest] = useState(false);
  const nextId = useRef(0);
  const feedRef = useRef<HTMLDivElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const followLatest = useRef(true);

  useEffect(() => { void getDocuments().then(setDocuments).catch(() => undefined); }, []);

  const visibleTurns = useMemo(() => {
    const needle = searchText.trim().toLocaleLowerCase();
    if (!needle) return turns;
    return turns.filter((turn) => `${turn.question} ${turn.result?.answer ?? ""} ${turn.error ?? ""}`.toLocaleLowerCase().includes(needle));
  }, [searchText, turns]);

  useEffect(() => {
    if (!followLatest.current || searchText) return;
    requestAnimationFrame(() => bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }));
  }, [pending, searchText, turns]);

  async function submit(value: string) {
    const text = value.trim();
    if (!text || pending) return;
    followLatest.current = true;
    setShowLatest(false);
    setSearchText("");
    setQuestion("");
    const id = nextId.current++;
    setTurns((current) => [...current, { id, question: text }]);
    setPending(true);
    try {
      const result = await askQuestion({ question: text, ...(documentId ? { document_id: documentId } : {}) });
      setTurns((current) => current.map((turn) => turn.id === id ? { ...turn, result } : turn));
    } catch (cause) {
      setTurns((current) => current.map((turn) => turn.id === id ? { ...turn, error: cause instanceof Error ? cause.message : "Something went wrong. Please try again." } : turn));
    } finally {
      setPending(false);
    }
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submit(question);
  }

  function startNewChat() {
    if (pending) return;
    followLatest.current = true;
    setTurns([]);
    setQuestion("");
    setSearchText("");
    setShowLatest(false);
  }

  function onFeedScroll() {
    if (!feedRef.current) return;
    const distanceFromBottom = feedRef.current.scrollHeight - feedRef.current.scrollTop - feedRef.current.clientHeight;
    const atLatest = distanceFromBottom < 100;
    followLatest.current = atLatest;
    setShowLatest(!atLatest && turns.length > 0 && !searchText);
  }

  function jumpToLatest() {
    followLatest.current = true;
    setShowLatest(false);
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }

  return (
    <div className="mx-auto flex h-[calc(100dvh-160px)] min-h-[400px] max-w-6xl flex-col gap-4 md:h-[calc(100dvh-140px)] md:gap-5">
      <header className="flex shrink-0 flex-wrap items-end justify-between gap-3">
        <div>
          <p className="mb-1.5 flex items-center gap-2 text-xs font-medium text-indigo-300"><Sparkles size={14}/> RAGForge assistant</p>
          <h1 className="text-2xl font-semibold tracking-tight text-white sm:text-[1.75rem]">Ask your knowledge base</h1>
          <p className="mt-1.5 text-sm text-zinc-400">Answers are grounded in the documents you have indexed.</p>
        </div>
        <div className="flex items-center gap-2">
          {turns.length > 0 && <span className="hidden text-xs tabular-nums text-zinc-500 sm:inline">{turns.length} {turns.length === 1 ? "exchange" : "exchanges"}</span>}
          <button type="button" onClick={startNewChat} disabled={!turns.length || pending} className="inline-flex min-h-10 items-center gap-2 rounded-lg border border-white/[0.09] bg-white/[0.025] px-3 text-xs font-medium text-zinc-300 transition hover:border-white/[0.16] hover:bg-white/[0.05] hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-300 disabled:cursor-not-allowed disabled:opacity-40"><Plus size={15}/> New chat</button>
        </div>
      </header>

      <section aria-label="Chat with your documents" className="flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl border border-white/[0.09] bg-[#101218] shadow-[0_18px_60px_-44px_rgba(0,0,0,0.9)]">
        <div className="flex shrink-0 flex-wrap items-center gap-2 border-b border-white/[0.07] bg-[#12141a] px-3 py-2.5 sm:px-4">
          <label className="flex min-w-0 flex-1 items-center gap-2 rounded-lg border border-white/[0.07] bg-[#0e1015] px-3 text-zinc-500 focus-within:border-indigo-400/40 sm:max-w-[300px]"><Search size={14} className="shrink-0"/><input value={searchText} onChange={(event) => setSearchText(event.target.value)} aria-label="Search this conversation" placeholder="Find in conversation" className="h-9 min-w-0 flex-1 bg-transparent text-xs text-zinc-200 outline-none placeholder:text-zinc-600"/></label>
          <label className="flex min-w-0 items-center gap-2 text-xs text-zinc-500"><span className="hidden sm:inline">Search scope</span><select aria-label="Search scope" value={documentId} onChange={(event) => setDocumentId(event.target.value)} disabled={pending} className="h-9 max-w-[180px] rounded-lg border border-white/[0.07] bg-[#0e1015] px-2.5 text-xs text-zinc-300 outline-none focus-visible:ring-2 focus-visible:ring-indigo-300 disabled:opacity-50"><option value="">All documents</option>{documents.map((document) => <option key={document.id} value={document.id}>{document.title}</option>)}</select></label>
        </div>

        <div ref={feedRef} onScroll={onFeedScroll} className="relative min-h-0 flex-1 overflow-y-auto overscroll-contain scroll-smooth px-4 py-5 sm:px-7 sm:py-7">
          {turns.length === 0 ? (
            <div className="mx-auto flex min-h-full max-w-2xl flex-col justify-center py-8">
              <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-xl border border-white/[0.08] bg-white/[0.035] text-indigo-200"><MessageSquare size={19}/></div>
              <p className="text-xs font-medium uppercase tracking-[0.12em] text-zinc-500">Your documents, in context</p>
              <h2 className="mt-2 text-xl font-medium tracking-tight text-white sm:text-2xl">What would you like to understand?</h2>
              <p className="mt-2 max-w-lg text-sm leading-6 text-zinc-400">Ask a question. RAGForge will search the selected documents and show the sources behind its response.</p>
              <div className="mt-7 grid gap-2 sm:grid-cols-3">{prompts.map((prompt) => <button key={prompt} type="button" onClick={() => void submit(prompt)} className="group min-h-[84px] rounded-xl border border-white/[0.075] bg-white/[0.02] p-3.5 text-left text-xs leading-5 text-zinc-300 transition hover:border-indigo-300/25 hover:bg-indigo-300/[0.045] hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-300"><span>{prompt}</span><ArrowUp size={14} className="mt-2.5 text-zinc-600 transition group-hover:translate-x-0.5 group-hover:text-indigo-300"/></button>)}</div>
            </div>
          ) : visibleTurns.length ? (
            <div className="mx-auto max-w-3xl space-y-7">
              {visibleTurns.map((turn, index) => <article key={turn.id} className="space-y-4">
                <div className="flex justify-end gap-2.5 sm:gap-3">
                  <div className="max-w-[88%] rounded-2xl rounded-br-md border border-indigo-300/15 bg-indigo-400/[0.11] px-4 py-3 text-sm leading-6 text-indigo-50 sm:max-w-[78%]">{turn.question}</div>
                  <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-white/[0.08] bg-white/[0.04] text-zinc-300"><UserRound size={15}/></div>
                </div>
                <div className="flex items-start gap-2.5 sm:gap-3">
                  <div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-indigo-300/10 bg-indigo-300/[0.07] text-indigo-200"><Bot size={16}/></div>
                  <div className="min-w-0 flex-1 rounded-2xl border border-white/[0.065] bg-white/[0.018] px-4 py-4 sm:px-5 sm:py-5">
                    <div className="mb-3 flex items-center justify-between gap-3"><div className="flex items-center gap-2 text-xs font-medium text-zinc-300">RAGForge <span className="h-1 w-1 rounded-full bg-zinc-600"/> <span className="font-normal text-zinc-500">Response {index + 1}</span></div>{turn.result && <span className="text-[10px] text-zinc-600">{turn.result.included_count} sources</span>}</div>
                    {turn.result ? <>
                      <AnswerContent text={turn.result.answer} sources={turn.result.sources} turnId={turn.id}/>
                      <div className="mt-5 border-t border-white/[0.06] pt-4">
                        <div className="mb-2.5 flex items-center gap-2 text-xs font-medium text-zinc-400"><BookOpen size={14} className="text-indigo-300"/> Sources <span className="font-normal text-zinc-600">{turn.result.included_count} used · {turn.result.retrieved_count} retrieved</span></div>
                        {turn.result.sources.length ? <div className="grid gap-2 sm:grid-cols-2">{turn.result.sources.map((source, sourceIndex) => {
                          const documentTitle = documents.find((document) => document.id === source.document_id)?.title ?? `Document ${source.document_id}`;
                          return <div id={`source-${turn.id}-${source.source_id.toLowerCase()}`} key={`${source.source_id}-${source.chunk_id}`} className="min-w-0 scroll-m-5"><details className="group rounded-xl border border-white/[0.065] bg-[#111319] transition open:border-indigo-300/15">
                            <summary className="flex min-h-12 cursor-pointer list-none items-center gap-2.5 px-3 py-2.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-indigo-300"><span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-white/[0.045] text-zinc-400"><FileText size={14}/></span><span className="min-w-0 flex-1"><span className="block truncate text-xs font-medium text-zinc-200">{source.source_id || `Source ${sourceIndex + 1}`}{source.page_number != null ? ` · p. ${source.page_number}` : ""}</span><span className="mt-0.5 block truncate text-[10px] text-zinc-600">{documentTitle} · chunk {source.chunk_index}</span></span><ChevronDown size={14} className="shrink-0 text-zinc-600 transition-transform group-open:rotate-180"/></summary>
                            <div className="space-y-1 border-t border-white/[0.05] px-3 py-2.5 text-[10px] leading-5 text-zinc-500"><p>Document: <span className="text-zinc-400">{documentTitle}</span></p><p className="break-all">Chunk ID: {source.chunk_id}</p></div>
                          </details></div>;
                        })}</div> : <p className="text-xs text-zinc-600">No source references were returned.</p>}
                        <p className="mt-3 text-[10px] text-zinc-600">{turn.result.context_tokens.toLocaleString()} context tokens</p>
                      </div>
                    </> : turn.error ? <div role="alert" className="rounded-xl border border-rose-300/15 bg-rose-300/[0.045] p-3.5 text-sm text-rose-200"><p className="font-medium">Could not complete this response</p><p className="mt-1 text-xs leading-5 text-rose-200/70">{turn.error}</p><button type="button" onClick={() => { setTurns((current) => current.filter((item) => item.id !== turn.id)); void submit(turn.question); }} disabled={pending} className="mt-3 text-xs font-medium text-rose-100 underline decoration-rose-200/30 underline-offset-4 disabled:opacity-50">Try again</button></div> : <div role="status" className="flex items-center gap-2 py-2 text-sm text-zinc-400"><LoaderCircle size={15} className="animate-spin text-indigo-300"/> Searching the selected documents…</div>}
                  </div>
                </div>
              </article>)}
              <div ref={bottomRef} aria-hidden="true" className="h-px"/>
            </div>
          ) : (
            <div className="mx-auto flex min-h-full max-w-3xl flex-col items-center justify-center py-10 text-center"><Search size={19} className="text-zinc-600"/><p className="mt-3 text-sm text-zinc-300">No matching messages</p><p className="mt-1 text-xs text-zinc-600">Try a shorter phrase or clear the search.</p><button type="button" onClick={() => setSearchText("")} className="mt-4 rounded-lg border border-white/[0.08] px-3 py-2 text-xs text-zinc-400 hover:text-white">Clear search</button></div>
          )}
          {showLatest && <button type="button" onClick={jumpToLatest} className="sticky bottom-2 left-1/2 z-10 mx-auto -mt-12 flex min-h-9 -translate-x-1/2 items-center gap-2 rounded-full border border-white/[0.1] bg-[#1b1d24] px-3.5 text-xs font-medium text-zinc-200 shadow-lg transition hover:bg-[#252833] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-300"><ArrowDown size={14}/> Latest message</button>}
        </div>

        <form onSubmit={onSubmit} className="shrink-0 border-t border-white/[0.07] bg-[#12141a] p-3 sm:p-4">
          <label htmlFor="chat-question" className="sr-only">Ask your documents</label>
          <div className="mx-auto flex max-w-3xl items-end gap-2 rounded-xl border border-white/[0.09] bg-[#0d0f14] p-2 pl-3 transition focus-within:border-indigo-300/30 focus-within:shadow-[0_0_0_3px_rgba(165,180,252,0.04)]">
            <textarea id="chat-question" value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); void submit(question); } }} placeholder="Ask a question about your documents…" rows={2} maxLength={5000} disabled={pending} className="max-h-32 min-h-11 flex-1 resize-y bg-transparent py-2 text-sm leading-6 text-zinc-100 outline-none placeholder:text-zinc-600 disabled:opacity-60"/>
            <button type="submit" disabled={!question.trim() || pending} aria-label="Send question" className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-indigo-300 text-[#101116] transition hover:bg-indigo-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-200 disabled:cursor-not-allowed disabled:bg-white/[0.06] disabled:text-zinc-600">{pending ? <LoaderCircle size={16} className="animate-spin"/> : <ArrowUp size={17}/>}</button>
          </div>
          <div className="mx-auto mt-2 flex max-w-3xl items-center justify-between gap-3 px-1"><p className="text-[10px] text-zinc-600">Enter to send · Shift + Enter for a new line</p><p className="text-[10px] text-zinc-600">{documentId ? "Searching one document" : "Searching all documents"}</p></div>
        </form>
      </section>
    </div>
  );
}

function AnswerContent({ text, sources, turnId }: { text: string; sources: QueryResponse["sources"]; turnId: number }) {
  const normalized = text
    .replace(/\\([\\`*_{}\[\]()#+.!|>-])/g, "$1")
    .replace(/\s+\*\s+(?=\*\*[^*]+?\*\*)/g, "\n- ");
  const lines = normalized.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
  const blocks: Array<{ type: "paragraph"; text: string } | { type: "list"; items: string[] }> = [];

  for (const line of lines) {
    if (/^(?:[-*+]\s+)/.test(line)) {
      const item = line.replace(/^(?:[-*+]\s+)/, "");
      const previous = blocks[blocks.length - 1];
      if (previous?.type === "list") previous.items.push(item);
      else blocks.push({ type: "list", items: [item] });
    } else {
      blocks.push({ type: "paragraph", text: line.replace(/^#{1,3}\s+/, "") });
    }
  }

  return <div className="space-y-3 break-words text-sm leading-7 text-zinc-200">
    {blocks.map((block, index) => block.type === "paragraph"
      ? <p key={index}>{renderInline(block.text, sources, turnId)}</p>
      : <ul key={index} className="space-y-2 pl-1">{block.items.map((item, itemIndex) => <li key={itemIndex} className="flex items-start gap-2.5"><span aria-hidden="true" className="mt-[0.72rem] h-1.5 w-1.5 shrink-0 rounded-full bg-indigo-300/70"/><span>{renderInline(item, sources, turnId)}</span></li>)}</ul>)}
  </div>;
}

function renderInline(text: string, sources: QueryResponse["sources"], turnId: number) {
  const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[S\d+\])/g);
  return parts.map((part, index) => {
    const citation = part.match(/^\[(S\d+)\]$/)?.[1];
    const source = citation ? sources.find((item) => item.source_id === citation) : undefined;
    if (source && citation) {
      return <button key={index} type="button" title={`Open source ${citation}`} onClick={() => {
        const element = document.getElementById(`source-${turnId}-${citation.toLowerCase()}`);
        const details = element?.querySelector("details");
        if (details) details.open = true;
        element?.scrollIntoView({ behavior: "smooth", block: "center" });
      }} className="mx-0.5 inline-flex translate-y-[-1px] items-center rounded-md border border-indigo-300/15 bg-indigo-300/[0.07] px-1.5 py-0.5 text-[10px] font-semibold leading-4 text-indigo-200 transition hover:border-indigo-200/30 hover:bg-indigo-300/[0.13] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-300">{citation}</button>;
    }
    if (part.startsWith("**") && part.endsWith("**")) return <strong key={index} className="font-semibold text-zinc-100">{part.slice(2, -2)}</strong>;
    if (part.startsWith("*") && part.endsWith("*")) return <em key={index} className="text-zinc-100">{part.slice(1, -1)}</em>;
    if (part.startsWith("`") && part.endsWith("`")) return <code key={index} className="rounded bg-white/[0.06] px-1.5 py-0.5 font-mono text-[0.85em] text-indigo-100">{part.slice(1, -1)}</code>;
    return <span key={index}>{part}</span>;
  });
}
