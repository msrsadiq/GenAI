"use client";

import Header from "@/components/Header";
import SlideSidebar from "@/components/SlideSidebar";
import { api } from "@/lib/api";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

type Project = { id: string; name: string };

export default function ProjectHomePage() {
  const params = useParams<{ id: string }>();
  const pid = params.id;
  const [project, setProject] = useState<Project | null>(null);
  const [drawer, setDrawer] = useState(false);

  useEffect(() => {
    api<Project>(`/projects/${pid}`).then(setProject).catch(() => setProject(null));
  }, [pid]);

  return (
    <div className="flex min-h-screen flex-col">
      <Header onToggleMenu={() => setDrawer(true)} projectId={pid} />
      <SlideSidebar open={drawer} onClose={() => setDrawer(false)} mode="project" projectId={pid} />

      <main className="mx-auto w-full max-w-7xl flex-1 p-4">
        <h1 className="mb-4 text-xl font-semibold">
          <span className="text-slate-700">{project?.name || "Project"}</span>{" "}
          <span className="text-slate-400">Project Home</span>
        </h1>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <Card title="Requirement Analyser" disabled />
          <Link href={`/projects/${pid}/tests/generator`} className="rounded-xl border bg-white p-5 shadow-card transition hover:-translate-y-0.5">
            <div className="text-lg font-semibold">Test Case Generator</div>
            <p className="mt-1 text-sm text-slate-600">Create tests from requirements with options.</p>
          </Link>
          <Card title="Bug Manager" disabled />
        </div>
      </main>
    </div>
  );
}

function Card({ title, disabled }: { title: string; disabled?: boolean }) {
  return (
    <div className={`rounded-xl border bg-white p-5 shadow-card ${disabled ? "opacity-60" : ""}`} title={disabled ? "Coming soon" : ""}>
      <div className="text-lg font-semibold">{title}</div>
      <p className="mt-1 text-sm text-slate-600">Coming soon.</p>
    </div>
  );
}