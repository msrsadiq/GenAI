"use client";

import { useEffect, useRef, useState } from "react";
import Image from "next/image";

export default function Header({
  onToggleMenu,
  projectId,
}: {
  onToggleMenu: () => void;
  projectId?: string;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function onDoc(e: MouseEvent) {
      if (!ref.current) return;
      if (!ref.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, []);

  return (
    <header className="sticky top-0 z-40 border-b bg-white/80 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-3 py-3">
        <button
          onClick={onToggleMenu}
          className="inline-flex h-9 w-9 items-center justify-center rounded-md border text-slate-600 hover:bg-slate-50"
          aria-label="Open menu"
          title="Menu"
        >
          <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor"><path strokeWidth="2" d="M4 6h16M4 12h16M4 18h16"/></svg>
        </button>

        <div className="pointer-events-none absolute left-1/2 -translate-x-1/2 flex items-center gap-2">
          <Image src="/logo.svg" width={28} height={28} alt="Qube.AI" />
          <span className="select-none text-base font-semibold tracking-wide text-qubeTeal">QUBE.AI</span>
        </div>

        <div className="relative" ref={ref}>
          <button
            onClick={() => setOpen((v) => !v)}
            className="flex h-9 w-9 items-center justify-center rounded-full bg-qubeTeal text-white shadow"
            aria-label="User menu"
          >
            <span className="text-sm font-bold">U</span>
          </button>
          {open && (
            <div className="absolute right-0 mt-2 w-44 overflow-hidden rounded-lg border bg-white shadow-card z-[100]">
              {projectId && (
                <a
                  href={`/projects/${projectId}/settings`}
                  onClick={() => setOpen(false)}
                  className="block px-3 py-2 text-sm hover:bg-slate-50"
                >
                  Settings
                </a>
              )}
              <button
                onClick={() => {
                  localStorage.removeItem("qube.user");
                  window.location.href = "/login";
                }}
                className="block w-full px-3 py-2 text-left text-sm text-red-600 hover:bg-red-50"
              >
                Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}