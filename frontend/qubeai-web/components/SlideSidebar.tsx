"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import clsx from "clsx";

export default function SlideSidebar({
  open,
  onClose,
  mode,
  projectId,
}: {
  open: boolean;
  onClose: () => void;
  mode: "main" | "project";
  projectId?: string;
}) {
  const pathname = usePathname();

  type NavItem = {
    href: string;
    label: string;
    disabled?: boolean;
  };

  const main: NavItem[] = [
    { href: "/home", label: "Home" },
    { href: "/users", label: "Users" },
  ];

  const project: NavItem[] = [
    { href: "/home", label: "Home" },
    { href: `/projects/${projectId}`, label: "Project Home" },
    { href: "#", label: "Bug Manager", disabled: true },
    { href: "#", label: "Requirement Analyser", disabled: true },
    { href: `/projects/${projectId}/settings`, label: "Settings" },
  ];

  const items = mode === "main" ? main : project;

  return (
    <>
      {open && <div className="fixed inset-0 z-40 bg-black/30" onClick={onClose} aria-hidden />}

      <aside
        className={clsx(
          "fixed inset-y-0 left-0 z-50 w-64 transform bg-white shadow-xl transition-transform",
          open ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="border-b p-4 text-xs font-semibold uppercase tracking-wider text-qubeTeal">
          {mode === "main" ? "Navigation" : "Project"}
        </div>
        <nav className="p-2">
          {items.map((it) =>
            it.disabled ? (
              <div
                key={it.label}
                className="cursor-not-allowed rounded-md px-3 py-2 text-sm text-slate-400"
                title="Coming soon"
              >
                {it.label}
              </div>
            ) : (
              <Link
                key={it.href}
                href={it.href}
                onClick={onClose}
                className={clsx(
                  "block rounded-md px-3 py-2 text-sm hover:bg-slate-50",
                  pathname === it.href ? "bg-slate-100 text-qubeTeal" : "text-slate-700"
                )}
              >
                {it.label}
              </Link>
            )
          )}
        </nav>
      </aside>
    </>
  );
}