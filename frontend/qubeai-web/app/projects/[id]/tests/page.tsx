"use client";

import Header from "@/components/Header";
import Sidebar from "@/components/SlideSidebar";
import { api } from "@/lib/api";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

type TestCase = { id: string; title: string; test_type: string; priority: string; steps: string[]; expected: string[]; created_at: string; };

export default function TestListPage() {
  const { id: pid } = useParams<{ id: string }>();
  const [tests, setTests] = useState<TestCase[]>([]);

  async function load() { setTests(await api<TestCase[]>(`/testcases?project_id=${pid}`)); }
  useEffect(() => { load(); }, [pid]);

  return (
    <div className="flex min-h-screen flex-col">
      <Header showProjectNav projectId={pid} />
      <div className="mx-auto flex w-full max-w-7xl flex-1 gap-6 p-4">
        <Sidebar mode="project" projectId={pid} />
        <main className="flex-1">
          <h1 className="mb-4 text-xl font-semibold">Test Cases</h1>
          {tests.length === 0 ? (
            <div className="rounded-lg border bg-white p-8 text-center text-slate-500">No saved tests yet.</div>
          ) : (
            <div className="grid grid-cols-1 gap-3">
              {tests.map((t) => (
                <div key={t.id} className="rounded-lg border bg-white p-4 shadow-sm">
                  <div className="flex items-center justify-between">
                    <div className="font-semibold">{t.title}</div>
                    <div className="text-xs text-slate-500">{new Date(t.created_at).toLocaleString()}</div>
                  </div>
                  <div className="mt-1 text-sm text-slate-600">{t.test_type} • Priority {t.priority}</div>
                  <ul className="ml-4 mt-2 list-disc text-sm">{t.steps.map((s, i) => (<li key={i}>{s}</li>))}</ul>
                  {!!t.expected?.length && <div className="mt-1 text-sm"><span className="text-slate-500">Expected:</span> {t.expected.join("; ")}</div>}
                </div>
              ))}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
