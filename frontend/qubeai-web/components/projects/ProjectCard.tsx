"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import Portal from "@/components/Portal";

export default function ProjectCard({
  project, onEdit, onDeleted,
}: {
  project: { id: string; name: string; domain: string; created_at: string };
  onEdit: () => void;
  onDeleted: () => void;
}) {
  const router = useRouter();
  const [menu, setMenu] = useState(false);
  const btnRef = useRef<HTMLButtonElement>(null);
  const [pos, setPos] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  useEffect(() => {
    function onDoc(e: MouseEvent) {
      if (btnRef.current && !btnRef.current.contains(e.target as Node)) {
        setMenu(false);
      }
    }
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, []);

  useEffect(() => {
    if (menu && btnRef.current) {
      const r = btnRef.current.getBoundingClientRect();
      setPos({ x: r.right - 160, y: r.bottom + 8 });
    }
  }, [menu]);

  async function remove() {
    if (!confirm("Delete this project?")) return;
    try {
      await api(`/projects/${project.id}`, { method: "DELETE" }); // 204 safe
      onDeleted();
    } catch (e: any) {
      alert(`Delete failed: ${e.message}`);
    }
  }

  return (
    <div className="relative rounded-xl border bg-white p-4 shadow-card">
      <div className="flex items-start justify-between">
        <div className="cursor-pointer" onClick={() => router.push(`/projects/${project.id}`)}>
          <div className="text-lg font-semibold text-slate-800">{project.name}</div>
          <div className="text-sm text-qubeTeal">Domain: {project.domain}</div>
          <div className="mt-1 text-xs text-slate-500">Created: {new Date(project.created_at).toLocaleString()}</div>
        </div>
        <button
          ref={btnRef}
          onClick={() => setMenu((v) => !v)}
          className="rounded-md px-2 py-1 text-slate-500 hover:bg-slate-50"
        >
          ⋮
        </button>
      </div>

      {menu && (
        <Portal>
          <div
            className="fixed z-[1000] w-40 overflow-hidden rounded-md border bg-white shadow-lg"
            style={{ left: `${pos.x}px`, top: `${pos.y}px` }}
          >
            <button
              onClick={() => { setMenu(false); onEdit(); }}
              className="block w-full px-3 py-2 text-left text-sm hover:bg-slate-50"
            >
              Edit
            </button>
            <button
              onClick={remove}
              className="block w-full px-3 py-2 text-left text-sm text-red-600 hover:bg-red-50"
            >
              Delete
            </button>
          </div>
        </Portal>
      )}
    </div>
  );
}