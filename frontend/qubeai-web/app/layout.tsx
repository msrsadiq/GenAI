import "./globals.css";
import type { Metadata } from "next";
import dynamic from "next/dynamic";

// ensure this runs only on the client to avoid hydration issues
const Pwa = dynamic(() => import("@/components/Pwa"), { ssr: false });

export const metadata: Metadata = {
  title: "Qube.AI",
  description: "Testing-Co-Pilot",
  themeColor: "#0ea5a4",
  manifest: "/manifest.webmanifest",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900">
        <Pwa />
        {children}
      </body>
    </html>
  );
}