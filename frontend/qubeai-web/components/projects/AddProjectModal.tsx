"use client";

import { api } from "@/lib/api";
import { useEffect, useRef, useState } from "react";

type ProjectIn = {
  name: string; domain: string; brief: string; tech_stack: string;
  figma_url: string; app_url: string; compliances: string;
};

export default function AddProjectModal({
  initial, onClose, onSaved,
}: {
  initial?: any;
  onClose: () => void;
  onSaved: () => void;
}) {
  const [form, setForm] = useState<ProjectIn>({
    name: initial?.name || "",
    domain: initial?.domain || "",
    brief: initial?.brief || "",
    tech_stack: initial?.tech_stack || "",
    figma_url: initial?.figma_url || "",
    app_url: initial?.app_url || "",
    compliances: initial?.compliances || "",
  });
  const [err, setErr] = useState<string>("");

  const dialogRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    function onDoc(e: MouseEvent) {
      if (!dialogRef.current) return;
      if (!dialogRef.current.contains(e.target as Node)) onClose();
    }
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, [onClose]);

  async function save() {
    setErr("");
    if (!form.name.trim() || !form.domain.trim()) {
      setErr("Name and Domain are required.");
      return;
    }
    try {
      if (initial?.id) {
        await api(`/projects/${initial.id}`, { method: "PATCH", json: form });
      } else {
        await api(`/projects`, { method: "POST", json: form });
      }
      onSaved();
    } catch (e: any) {
      if (e.message.includes("409")) setErr("Project name already exists.");
      else setErr(e.message);
    }
  }

  return (
    <div className="fixed inset-0 z-50 grid place-items-center bg-black/30 p-4">
      <div ref={dialogRef} className="w-full max-w-xl rounded-xl border bg-white p-5 shadow-card">
        <div className="mb-4 text-lg font-semibold">{initial ? "Edit Project" : "Add Project"}</div>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Project Name *" value={form.name} onChange={(v) => setForm((s) => ({ ...s, name: v }))} />
          <Field label="Domain *" value={form.domain} onChange={(v) => setForm((s) => ({ ...s, domain: v }))} />
          <Field label="Brief" value={form.brief} onChange={(v) => setForm((s) => ({ ...s, brief: v }))} colSpan={2}/>
          <Field label="Tech Stack" value={form.tech_stack} onChange={(v) => setForm((s) => ({ ...s, tech_stack: v }))} colSpan={2}/>
          <Field label="Figma URL" value={form.figma_url} onChange={(v) => setForm((s) => ({ ...s, figma_url: v }))}/>
          <Field label="App URL" value={form.app_url} onChange={(v) => setForm((s) => ({ ...s, app_url: v }))}/>
          <Field label="Compliances" value={form.compliances} onChange={(v) => setForm((s) => ({ ...s, compliances: v }))} colSpan={2}/>
        </div>
        {err && <div className="mt-3 rounded-md bg-red-50 p-2 text-sm text-red-600">{err}</div>}
        <div className="mt-4 flex justify-end gap-2">
          <button onClick={onClose} className="rounded-md border px-4 py-2 text-sm">Cancel</button>
          <button onClick={save} className="rounded-md bg-qubeTeal px-4 py-2 text-sm font-medium text-white">Save</button>
        </div>
      </div>
    </div>
  );
}

function Field({ label, value, onChange, colSpan = 1 }: { label: string; value: string; onChange: (v: string) => void; colSpan?: 1 | 2 }) {
  return (
    <div className={colSpan === 2 ? "col-span-2" : ""}>
      <label className="block text-xs font-semibold">{label}</label>
      <input className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
             value={value} onChange={(e) => onChange(e.target.value)} />
    </div>
  );
}