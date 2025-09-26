"use client";

import Image from "next/image";
import { useRouter } from "next/navigation";
import { useState } from "react";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const router = useRouter();

  function submit() {
    if (!username || !password) return;
    localStorage.setItem("qube.user", JSON.stringify({ username }));
    router.push("/home");
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 p-4">
      <div className="w-full max-w-md rounded-2xl border bg-white p-6 shadow-card">
        <h1 className="mb-2 text-center text-xl font-bold text-qubeTeal">Welcome</h1>

        <div className="mb-5 flex flex-col items-center gap-2">
          <Image src="/logo.svg" width={48} height={48} alt="Qube.AI" />
          <div className="text-xl font-bold">QUBE.AI</div>
          <div className="text-sm text-slate-500">QE-Co-Pilot</div>
        </div>

        <label className="block text-sm font-medium">Username</label>
        <input
          className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
          placeholder="john.doe"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        <label className="mt-3 block text-sm font-medium">Password</label>
        <input
          type="password"
          className="mt-1 w-full rounded-md border px-3 py-2 outline-none focus:border-qubeTeal"
          placeholder="••••••••"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit()}
        />

        <button
          onClick={submit}
          className="mt-5 w-full rounded-md bg-qubeTeal px-4 py-2 font-medium text-white hover:bg-teal-600"
        >
          Login
        </button>
      </div>
    </div>
  );
}