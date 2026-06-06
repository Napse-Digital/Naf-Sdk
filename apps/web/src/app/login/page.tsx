// Tela de login (/login). Split premium: painel de marca + formulário.
import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { Check } from "lucide-react";
import { LogoMark } from "@/components/brand/logo";
import { LoginForm } from "@/components/auth/login-form";

export const metadata: Metadata = {
  title: "Entrar",
  description: "Acesse o control plane da sua operação Napse.",
};

const POINTS = [
  "Agentes, fluxos e memória num só lugar",
  "Governança, evals e auditoria nativas",
  "Integrações e canais conectados",
];

export default function LoginPage() {
  return (
    <div className="flex min-h-screen">
      {/* Painel de marca */}
      <aside className="relative hidden w-1/2 overflow-hidden bg-gradient-to-br from-emerald-600 to-emerald-700 lg:flex">
        <Image
          src="/brand/agent-2.png"
          alt=""
          fill
          sizes="50vw"
          className="object-cover object-center opacity-20 mix-blend-luminosity"
        />
        <div className="grain absolute inset-0" aria-hidden />
        <div
          className="pointer-events-none absolute -bottom-24 -left-24 h-80 w-80 rounded-full bg-emerald-400/30 blur-3xl"
          aria-hidden
        />
        <div className="relative z-10 flex w-full flex-col justify-between p-12">
          <Link href="/" className="inline-flex items-center gap-2">
            <LogoMark className="h-8 w-8" />
            <span className="text-xl font-semibold tracking-tight text-white">
              napse
            </span>
          </Link>

          <div>
            <h2 className="max-w-sm text-3xl font-bold leading-tight tracking-tight text-white">
              Opere seus agentes com controle total.
            </h2>
            <ul className="mt-6 space-y-3">
              {POINTS.map((point) => (
                <li
                  key={point}
                  className="flex items-center gap-3 text-emerald-50"
                >
                  <span className="flex h-5 w-5 items-center justify-center rounded-full bg-white/15">
                    <Check className="h-3 w-3" />
                  </span>
                  {point}
                </li>
              ))}
            </ul>
          </div>

          <p className="text-sm text-emerald-100/80">
            © {new Date().getFullYear()} Napse Digital Solutions
          </p>
        </div>
      </aside>

      {/* Painel do formulário */}
      <main className="flex w-full flex-col items-center justify-center bg-background px-6 py-12 lg:w-1/2">
        <LoginForm />
      </main>
    </div>
  );
}
