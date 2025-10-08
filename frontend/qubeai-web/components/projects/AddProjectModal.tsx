"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";

type ProjectIn = {
  name: string;
  domain: string;
  brief?: string;
  tech_stack?: string;
  figma_url?: string;
  app_url?: string;
  compliances?: string;
};

type Project = ProjectIn & {
  id: string;
  created_at: string;
};

export default function AddProjectModal({
  initial,
  onClose,
  onSaved,
}: {
  initial?: Project;
  onClose: () => void;
  onSaved: () => void;
}) {
  const editing = !!initial;

  const [name, setName] = useState(initial?.name ?? "");
  const [domain, setDomain] = useState(initial?.domain ?? "");
  const [brief, setBrief] = useState(initial?.brief ?? "");
  const [tech, setTech] = useState(initial?.tech_stack ?? "");
  const [figma, setFigma] = useState(initial?.figma_url ?? "");
  const [app, setApp] = useState(initial?.app_url ?? "");
  const [comp, setComp] = useState(initial?.compliances ?? "");

  const [saving, setSaving] = useState(false);
  const [err, setErr] = useState<string>("");

  const panelRef = useRef<HTMLDivElement>(null);

  // Close on outside click
  useEffect(() => {
    function onDoc(e: MouseEvent) {
      if (!panelRef.current) return;
      if (!panelRef.current.contains(e.target as Node)) onClose();
    }
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, [onClose]);

  // Close on Esc
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") onClose();
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setErr("");

    const nm = name.trim();
    const dm = domain.trim();

    if (!nm || !dm) {
      setErr("Project Name and Domain are required.");
      return;
    }

    const payload: ProjectIn = {
      name: nm,
      domain: dm,
      brief: brief ?? "",
      tech_stack: tech ?? "",
      figma_url: figma ?? "",
      app_url: app ?? "",
      compliances: comp ?? "",
    };

    setSaving(true);
    try {
      if (editing && initial) {
        await api<Project>(`/projects/${initial.id}`, {
          method: "PATCH",
          json: payload,
        });
      } else {
        await api<Project>("/projects", { method: "POST", json: payload });
      }
      onSaved(); // let parent reload
    } catch (e: any) {
      // Show readable errors (409 duplicate name from BE etc.)
      const msg = String(e?.message || e);
      if (msg.includes("409") && msg.toLowerCase().includes("already")) {
        setErr("A project with this name already exists.");
      } else if (msg.includes("422")) {
        setErr("Validation failed. Please check the fields.");
      } else {
        setErr(msg.replace(/^Error:\s*/, ""));
      }
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <div className="fixed inset-0 z-[1000] bg-black/30" />
      <div className="fixed inset-0 z-[1001] flex items-center justify-center p-4">
        <div
          ref={panelRef}
          className="w-full max-w-xl rounded-2xl border bg-white shadow-card"
        >
          <div className="flex items-center justify-between border-b px-4 py-3">
            <h2 className="text-base font-semibold">
              {editing ? "Edit Project" : "Add Project"}
            </h2>
            <button
              onClick={onClose}
              className="rounded-md p-1 text-slate-500 hover:bg-slate-100"
              aria-label="Close"
            >
              ✕
            </button>
          </div>

          <form onSubmit={onSubmit} className="px-4 py-4">
            {err && (
              <div className="mb-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                {err}
              </div>
            )}

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <label className="block text-sm font-medium">
                  Project Name <span className="text-red-500">*</span>
                </label>
                <input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                  placeholder="e.g., Demo E-Commerce"
                  required
                />
              </div>

              <div className="sm:col-span-2">
                <label className="block text-sm font-medium">
                  Domain <span className="text-red-500">*</span>
                </label>
                <input
                  value={domain}
                  onChange={(e) => setDomain(e.target.value)}
                  className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                  placeholder="e.g., QA, E-Commerce"
                  required
                />
              </div>

              <div className="sm:col-span-2">
                <label className="block text-sm font-medium">Brief</label>
                <textarea
                  value={brief}
                  onChange={(e) => setBrief(e.target.value)}
                  className="mt-1 h-20 w-full resize-y rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                  placeholder="Short description"
                />
              </div>

              <div>
                <label className="block text-sm font-medium">Tech Stack</label>
                <input
                  value={tech}
                  onChange={(e) => setTech(e.target.value)}
                  className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                  placeholder="Next.js, FastAPI"
                />
              </div>

              <div>
                <label className="block text-sm font-medium">Figma URL</label>
                <input
                  value={figma}
                  onChange={(e) => setFigma(e.target.value)}
                  className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                  placeholder="https://..."
                />
              </div>

              <div>
                <label className="block text-sm font-medium">App URL</label>
                <input
                  value={app}
                  onChange={(e) => setApp(e.target.value)}
                  className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                  placeholder="https://..."
                />
              </div>

              <div>
                <label className="block text-sm font-medium">Compliances</label>
                <input
                  value={comp}
                  onChange={(e) => setComp(e.target.value)}
                  className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
                  placeholder="GDPR, SOC2"
                />
              </div>
            </div>

            <div className="mt-5 flex justify-end gap-2">
              <button
                type="button"
                onClick={onClose}
                className="rounded-md border px-4 py-2 text-sm hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={saving}
                className="rounded-md bg-qubeTeal px-4 py-2 text-sm font-medium text-white hover:bg-teal-600 disabled:opacity-60"
              >
                {saving ? (editing ? "Saving..." : "Creating...") : (editing ? "Save" : "Create")}
              </button>
            </div>
          </form>
        </div>
      </div>
    </>
  );
}
