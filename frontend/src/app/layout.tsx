import type { Metadata } from "next";
import React from "react";
import { AppShell } from "@/components/AppShell";
import { SessionProvider } from "@/context/SessionContext";
import "./globals.css";

export const metadata: Metadata = {
  title: "AUREVION — KYC Intelligence Console",
  description: "Ontología KYC, grafos CYCLE, búsqueda híbrida y agentes HITL auditables.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>
        <SessionProvider>
          <AppShell>{children}</AppShell>
        </SessionProvider>
      </body>
    </html>
  );
}
