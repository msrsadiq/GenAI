import Header from "@/components/Header";
import Sidebar from "@/components/SlideSidebar";

export default function UsersPage() {
  return (
    <>
      <Header />
      <div className="mx-auto flex w-full max-w-7xl gap-6 p-4">
        <Sidebar mode="main" />
        <main className="flex-1">
          <h1 className="text-xl font-semibold">Users</h1>
          <div className="mt-2 rounded-lg border bg-white p-6 text-slate-500">Under development…</div>
        </main>
      </div>
    </>
  );
}
