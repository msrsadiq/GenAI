"use client";

import Header from "@/components/Header";
import Sidebar from "@/components/SlideSidebar";
import { api } from "@/lib/api";
import { useParams } from "next/navigation";
import { useState } from "react";

export default function GeneratorPage() {
  const { id: pid } = useParams<{ id: string }>();

  const [ingestText, setIngestText] = useState("");
  const [query, setQuery] = useState("");
  const [hits, setHits] = useState<{ score: number; text: string }[]>([]);
  const [reqText, setReqText] = useState("");
  const [tests, setTests] = useState<any[]>([]);
  const [includeSecurity, setIncludeSecurity] = useState(true);
  const [includeEdge, setIncludeEdge] = useState(true);

  async function ingest() {
    if (!ingestText.trim()) return;
    await api("/rag/ingest", { method: "POST", json: { project_id: pid, text: ingestText, source: "ui" } });
    setIngestText("");
    alert("Ingested.");
  }

  async function search() {
    const res = await api<{ hits: { score: number; text: string }[] }>("/rag/search/advanced", {
      method: "POST", json: { project_id: pid, query, top_k: 8 },
    });
    setHits(res.hits);
  }

  async function generate() {
    const res = await api<{ tests: any[]; created_at: string }>("/tests/generate", {
      method: "POST",
      json: {
        project_id: pid,
        test_type: "Functional Testing",
        requirement_text: reqText,
        search_queries: query ? [query] : [],
        advanced_options: [
          { key: "security scenarios", enabled: includeSecurity },
          { key: "add edge cases", enabled: includeEdge },
        ],
      },
    });
    setTests(res.tests);
  }

  return (
    <div className="flex min-h-screen flex-col">
      <Header showProjectNav projectId={pid} />
      <div className="mx-auto flex w-full max-w-7xl flex-1 gap-6 p-4">
        <Sidebar mode="project" projectId={pid} />
        <main className="flex-1">
          <h1 className="mb-4 text-xl font-semibold">Test Case Generator</h1>

          <section className="mb-6 rounded-xl border bg-white p-5 shadow-card">
            <h2 className="text-lg font-semibold">1) Ingest requirement text</h2>
            <textarea className="mt-2 w-full rounded-md border p-3 outline-none focus:border-qubeTeal"
                      rows={4} placeholder="Paste requirements here…" value={ingestText}
                      onChange={(e) => setIngestText(e.target.value)} />
            <button onClick={ingest} className="mt-2 rounded-md bg-qubeTeal px-4 py-2 text-sm font-medium text-white">Ingest</button>
          </section>

          <section className="mb-6 rounded-xl border bg-white p-5 shadow-card">
            <h2 className="text-lg font-semibold">2) Advanced search</h2>
            <div className="mt-2 flex items-center gap-2">
              <input className="w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                     placeholder="Search…" value={query} onChange={(e) => setQuery(e.target.value)} />
              <button onClick={search} className="rounded-md border px-4 py-2 text-sm">Search</button>
            </div>
            {!!hits.length && (
              <ul className="mt-3 space-y-2">
                {hits.map((h, i) => (
                  <li key={i} className="rounded-md border bg-slate-50 p-2 text-sm">
                    <span className="text-qubeTeal mr-2">[{h.score.toFixed(2)}]</span>{h.text}
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="mb-6 rounded-xl border bg-white p-5 shadow-card">
            <h2 className="text-lg font-semibold">3) Generate tests</h2>
            <textarea className="mt-2 w-full rounded-md border p-3 outline-none focus:border-qubeTeal"
                      rows={3} placeholder="e.g., As a user, I can log in with email and password…"
                      value={reqText} onChange={(e) => setReqText(e.target.value)} />
            <div className="mt-2 flex items-center gap-4 text-sm">
              <label className="flex items-center gap-2">
                <input type="checkbox" checked={includeSecurity} onChange={(e) => setIncludeSecurity(e.target.checked)} />
                Security scenarios
              </label>
              <label className="flex items-center gap-2">
                <input type="checkbox" checked={includeEdge} onChange={(e) => setIncludeEdge(e.target.checked)} />
                Add edge cases
              </label>
            </div>
            <button onClick={generate} className="mt-2 rounded-md bg-qubeTeal px-4 py-2 text-sm font-medium text-white">Generate</button>

            {!!tests.length && (
              <div className="mt-4 grid grid-cols-1 gap-3">
                {tests.map((t, i) => (
                  <div key={i} className="rounded-lg border bg-slate-50 p-3">
                    <div className="font-semibold">{t.title}</div>
                    <ul className="ml-4 mt-1 list-disc text-sm">{t.steps.map((s: string, j: number) => (<li key={j}>{s}</li>))}</ul>
                    <div className="mt-1 text-sm"><span className="text-slate-500">Expected:</span> {t.expected}</div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </main>
      </div>
    </div>
  );
}
