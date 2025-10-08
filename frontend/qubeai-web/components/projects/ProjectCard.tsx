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
  const menuRef = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  useEffect(() => {
    if (menu && btnRef.current) {
      const r = btnRef.current.getBoundingClientRect();
      setPos({ x: r.right - 160, y: r.bottom + 8 }); // dropdown width ~160
    }
  }, [menu]);

  async function remove() {
    if (!confirm("Delete this project?")) return;
    try {
      await api(`/projects/${project.id}`, { method: "DELETE" }); // 204 -> ok
      setMenu(false);
      onDeleted();
    } catch (e: any) {
      alert(`Delete failed: ${e.message}`);
    }
  }

  return (
    <div className="relative rounded-xl border bg-white p-4 shadow-card">
      <div className="flex items-start justify-between">
        <div
          className="cursor-pointer"
          onClick={() => router.push(`/projects/${project.id}`)}
        >
          <div className="text-lg font-semibold text-slate-800">
            {project.name}
          </div>
          <div className="text-sm text-qubeTeal">Domain: {project.domain}</div>
          <div className="mt-1 text-xs text-slate-500">
            Created: {new Date(project.created_at).toLocaleString()}
          </div>
        </div>

        <button
          ref={btnRef}
          onClick={() => setMenu((v) => !v)}
          className="rounded-md px-2 py-1 text-slate-500 hover:bg-slate-50"
          aria-haspopup="menu"
          aria-expanded={menu}
          aria-controls={`menu-${project.id}`}
        >
          ⋮
        </button>
      </div>

      {menu && (
        <Portal>
          <>
            {/* Backdrop closes menu when clicking anywhere outside */}
            <div
              className="fixed inset-0 z-[999]"
              onClick={() => setMenu(false)}
              aria-hidden
            />
            <div
              id={`menu-${project.id}`}
              ref={menuRef}
              className="fixed z-[1000] w-40 overflow-hidden rounded-md border bg-white shadow-lg"
              style={{ left: `${pos.x}px`, top: `${pos.y}px` }}
              // prevent backdrop from catching clicks inside the menu
              onClick={(e) => e.stopPropagation()}
            >
              <button
                onClick={() => {
                  setMenu(false);
                  onEdit();
                }}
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
          </>
        </Portal>
      )}
    </div>
  );
}