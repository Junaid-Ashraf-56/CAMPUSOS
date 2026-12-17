import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "@/components/Providers";
import { RoleSwitcherNav } from "@/components/RoleSwitcher";

export const metadata: Metadata = {
  title: "CampusOS — AI-Powered Smart Campus Management",
  description:
    "Unified paperless university workflows, verifiable credentials, at-risk student analytics, predictive operations, and RAG policy intelligence.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
        <Providers>
          <RoleSwitcherNav />
          <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6">
            {children}
          </main>
          <footer className="border-t border-slate-200/70 bg-white py-4 text-center text-xs text-slate-500">
            CampusOS Smart University Platform • Paperless Workflows • SHA-256 Verifiable Credentials • Predictive AI Operations
          </footer>
        </Providers>
      </body>
    </html>
  );
}
