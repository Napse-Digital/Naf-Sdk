// Root layout da aplicação Napse. Define fontes, metadata e shell global.
import type { Metadata } from "next";
import { Inter, Geist_Mono } from "next/font/google";
import "./globals.css";
import { Toaster } from "@/components/ui/sonner";

const inter = Inter({
  variable: "--font-sans",
  subsets: ["latin"],
  display: "swap",
});

const mono = Geist_Mono({
  variable: "--font-mono",
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "Napse — Agentes de IA para automatizar seus fluxos",
    template: "%s · Napse",
  },
  description:
    "Automatize seus fluxos de trabalho com agentes inteligentes. A plataforma Napse para criar, orquestrar e operar agentes de IA em cada área do seu negócio.",
  applicationName: "Napse",
  metadataBase: new URL("https://napse.digital"),
  openGraph: {
    title: "Napse — Agentes de IA para automatizar seus fluxos",
    description:
      "Crie, orquestre e opere agentes inteligentes. Simples. Inteligente. Eficiente.",
    siteName: "Napse",
    locale: "pt_BR",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html
      lang="pt-BR"
      data-scroll-behavior="smooth"
      className={`${inter.variable} ${mono.variable} h-full`}
    >
      <body className="flex min-h-full flex-col">
        {children}
        <Toaster richColors position="top-right" />
      </body>
    </html>
  );
}
