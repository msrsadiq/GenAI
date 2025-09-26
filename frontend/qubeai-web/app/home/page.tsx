"use client";

import { useEffect, useState } from "react";
import Header from "@/components/Header";
import SlideSidebar from "@/components/SlideSidebar";
import { api } from "@/lib/api";
import AddProjectModal from "@/components/projects/AddProjectModal";
import ProjectCard from "@/components/projects/ProjectCard";

type Project = {
  id: string; name: string; domain: string; created_at: string;
  brief: string; tech_stack: string; figma_url: string; app_url: string; compliances: string;
};

export default function HomePage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [drawer, setDrawer] = useState(false);
  const [modal, setModal] = useState(false);
  const [editing, setEditing] = useState<Project | null>(null);
  const [error, setError] = useState<string>("");

  async function load() {
    setError("");
    try {
      const data = await api<Project[]>("/projects");
      setProjects(data);
    } catch (e: any) {
      setError(e.message || "Failed to load projects");
      setProjects([]);
    }
  }
  useEffect(() => { load(); }, []);

  return (
    <div className="flex min-h-screen flex-col">
      <Header onToggleMenu={() => setDrawer(true)} />
      <SlideSidebar open={drawer} onClose={() => setDrawer(false)} mode="main" />

      <div className="mx-auto w-full max-w-7xl flex-1 p-4">
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-xl font-semibold"><span className="text-qubeTeal">Project</span> List</h1>
          <button
            onClick={() => { setEditing(null); setModal(true); }}
            className="rounded-md bg-qubeTeal px-4 py-2 text-sm font-medium text-white hover:bg-teal-600"
          >
            Add Project
          </button>
        </div>

        {error && (
          <div className="mb-3 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {projects.length === 0 && !error ? (
          <div className="rounded-lg border bg-white p-8 text-center text-slate-500">No projects yet.</div>
        ) : (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {projects.map((p) => (
              <ProjectCard
                key={p.id}
                project={p}
                onEdit={() => { setEditing(p); setModal(true); }}
                onDeleted={load}
              />
            ))}
          </div>
        )}
      </div>

      {modal && (
        <AddProjectModal
          initial={editing || undefined}
          onClose={() => setModal(false)}
          onSaved={() => { setModal(false); load(); }}
        />
      )}

      <footer className="border-t bg-white/70">
        <div className="mx-auto max-w-7xl px-4 py-3 text-center text-xs text-slate-500">
          © {new Date().getFullYear()} Qube.AI
        </div>
      </footer>
    </div>
  );
}