// Landing page da Napse (/). Marketing premium: hero, soluções, métricas, passos e CTA.
// Linguagem de produto Napse — sem nomenclatura interna na UI.
import Image from "next/image";
import Link from "next/link";
import {
  Activity,
  ArrowRight,
  Bot,
  Check,
  MessagesSquare,
  Plug,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Workflow,
  Zap,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { LogoMark } from "@/components/brand/logo";
import { Reveal } from "@/components/marketing/reveal";
import { SiteHeader } from "@/components/marketing/site-header";
import { SiteFooter } from "@/components/marketing/site-footer";

const FEATURES = [
  {
    icon: MessagesSquare,
    title: "Atendimento inteligente",
    desc: "Agentes que respondem, qualificam e resolvem em qualquer canal, com o tom da sua marca.",
  },
  {
    icon: Bot,
    title: "Vendas autônomas",
    desc: "Prospecção, nutrição e follow-up que avançam negociações sem parar.",
  },
  {
    icon: Workflow,
    title: "Operações automatizadas",
    desc: "Fluxos que executam tarefas repetitivas com governança e rastreabilidade.",
  },
  {
    icon: Plug,
    title: "Integrações nativas",
    desc: "Conecte WhatsApp, e-mail, CRM e seus sistemas em minutos.",
  },
];

const STATS = [
  { value: "+98%", label: "Precisão nas respostas", icon: TrendingUp },
  { value: "-70%", label: "Redução de custo operacional", icon: TrendingUp },
  { value: "+3.5x", label: "Produtividade das equipes", icon: Activity },
  { value: "24/7", label: "Operação sem interrupções", icon: ShieldCheck },
];

const STEPS = [
  {
    n: "01",
    icon: Plug,
    title: "Conecte",
    desc: "Integre seus canais e sistemas com poucos cliques.",
  },
  {
    n: "02",
    icon: Sparkles,
    title: "Configure",
    desc: "Defina objetivos, regras e o conhecimento dos seus agentes.",
  },
  {
    n: "03",
    icon: Zap,
    title: "Automatize",
    desc: "Coloque os agentes para operar e acompanhe tudo em tempo real.",
  },
];

const TRUST = ["Eightech", "Lumina", "Nordia", "Vortex", "Cassio", "Mauá"];

export default function LandingPage() {
  return (
    <>
      <SiteHeader />
      <main className="flex-1">
        <Hero />
        <TrustBar />
        <Features />
        <Stats />
        <Steps />
        <CallToAction />
      </main>
      <SiteFooter />
    </>
  );
}

function Hero() {
  return (
    <section className="grain relative overflow-hidden">
      <div className="bg-mesh absolute inset-0 -z-10" aria-hidden />
      <div className="bg-dotgrid absolute inset-0 -z-10 opacity-40" aria-hidden />
      <div
        className="pointer-events-none absolute -top-40 right-0 -z-10 h-[40rem] w-[40rem] rounded-full bg-emerald-200/30 blur-3xl"
        aria-hidden
      />
      <div className="relative z-10 mx-auto grid max-w-7xl items-center gap-12 px-4 py-20 sm:px-6 lg:grid-cols-2 lg:px-8 lg:py-28">
        <div>
          <Reveal>
            <span className="gradient-border inline-flex items-center gap-2 rounded-full bg-card/80 px-3.5 py-1.5 text-sm font-medium text-muted-foreground shadow-sm backdrop-blur">
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary opacity-60" />
                <span className="relative inline-flex h-2 w-2 rounded-full bg-primary" />
              </span>
              Plataforma de agentes de IA
            </span>
          </Reveal>

          <Reveal delay={60}>
            <h1 className="mt-6 text-5xl font-bold leading-[1.05] tracking-tight text-balance text-slate-900 sm:text-6xl lg:text-7xl">
              Automatize seus fluxos de trabalho com{" "}
              <span className="text-gradient-brand animate-shimmer">
                agentes inteligentes
              </span>
            </h1>
          </Reveal>

          <Reveal delay={120}>
            <p className="mt-6 max-w-xl text-lg text-muted-foreground">
              A Napse cria, orquestra e opera agentes de IA para cada área do seu
              negócio — do atendimento às operações — com governança de ponta a
              ponta.
            </p>
          </Reveal>

          <Reveal delay={180}>
            <div className="mt-8 flex flex-wrap gap-3">
              <Button
                render={<Link href="/login" />}
                size="lg"
                className="btn-glow h-12 rounded-xl px-6 text-sm font-semibold"
              >
                Agende demonstração
                <ArrowRight className="h-4 w-4" />
              </Button>
              <Button
                render={<Link href="#solucoes" />}
                size="lg"
                variant="outline"
                className="h-12 rounded-xl bg-card/70 px-6 text-sm font-semibold backdrop-blur"
              >
                Conheça as soluções
              </Button>
            </div>
          </Reveal>

          <Reveal delay={240}>
            <ul className="mt-8 flex flex-wrap gap-x-6 gap-y-2 text-sm text-muted-foreground">
              {["Onboarding guiado", "Sem cartão de crédito", "Suporte dedicado"].map(
                (item) => (
                  <li key={item} className="inline-flex items-center gap-2">
                    <span className="flex h-5 w-5 items-center justify-center rounded-full bg-accent text-accent-foreground">
                      <Check className="h-3 w-3" />
                    </span>
                    {item}
                  </li>
                ),
              )}
            </ul>
          </Reveal>
        </div>

        <Reveal delay={120}>
          <AgentShowcase />
        </Reveal>
      </div>
    </section>
  );
}

// Vitrine premium do agente: moldura em vidro + chips flutuantes.
function AgentShowcase() {
  return (
    <div className="relative mx-auto w-full max-w-md">
      <div
        className="absolute -inset-6 -z-10 rounded-[3rem] bg-emerald-300/30 blur-3xl"
        aria-hidden
      />
      <div className="glow-mint relative aspect-[4/5] overflow-hidden rounded-[2.5rem] border border-white/60 bg-gradient-to-b from-emerald-50 via-white to-emerald-50/40 shadow-xl">
        <Image
          src="/brand/agent.png"
          alt="Agente inteligente da Napse"
          fill
          priority
          sizes="(max-width: 1024px) 90vw, 480px"
          className="object-cover object-top"
        />
        <div
          className="absolute inset-0 bg-gradient-to-t from-white/40 via-transparent to-transparent"
          aria-hidden
        />
      </div>

      <div className="animate-float absolute -left-4 top-12 flex items-center gap-2 rounded-2xl border border-white/70 bg-white/85 px-3 py-2 shadow-lg backdrop-blur">
        <span className="h-2 w-2 rounded-full bg-primary" />
        <span className="text-xs font-semibold text-foreground">
          Agente ativo
        </span>
      </div>

      <div className="animate-float-slow absolute -right-4 top-1/3 flex items-center gap-2 rounded-2xl border border-white/70 bg-white/85 px-3 py-2 shadow-lg backdrop-blur">
        <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-accent text-accent-foreground">
          <TrendingUp className="h-4 w-4" />
        </span>
        <div className="leading-tight">
          <p className="text-xs font-semibold text-foreground">98% precisão</p>
          <p className="text-[10px] text-muted-foreground">últimas 24h</p>
        </div>
      </div>

      <div className="animate-float absolute -bottom-3 right-6 flex items-center gap-2 rounded-2xl border border-white/70 bg-white/85 px-3 py-2 shadow-lg backdrop-blur">
        <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-accent text-accent-foreground">
          <Activity className="h-4 w-4" />
        </span>
        <span className="text-xs font-semibold text-foreground">
          1.2k execuções
        </span>
      </div>
    </div>
  );
}

function TrustBar() {
  return (
    <section className="border-y border-border bg-card/60">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <p className="text-center text-sm text-muted-foreground">
          Empresas que confiam na Napse
        </p>
        <div className="mt-5 flex flex-wrap items-center justify-center gap-x-10 gap-y-4">
          {TRUST.map((name) => (
            <span
              key={name}
              className="text-lg font-semibold tracking-tight text-slate-400 transition-colors hover:text-slate-600"
            >
              {name}
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}

function Features() {
  return (
    <section id="solucoes" className="scroll-mt-20">
      <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <Reveal>
          <div className="max-w-2xl">
            <h2 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
              Agentes de IA para cada área do seu negócio
            </h2>
            <p className="mt-4 text-lg text-muted-foreground">
              Uma plataforma única para orquestrar agentes que conversam, decidem
              e executam — conectados aos seus dados e ferramentas.
            </p>
          </div>
        </Reveal>

        <div className="mt-12 grid items-center gap-10 lg:grid-cols-2">
          <div className="grid gap-4 sm:grid-cols-2">
            {FEATURES.map((feature, i) => (
              <Reveal key={feature.title} delay={i * 80}>
                <Card className="gradient-border h-full gap-3 p-5 transition-all duration-300 hover:-translate-y-1 hover:shadow-lg">
                  <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-400 to-emerald-600 text-white shadow-sm">
                    <feature.icon className="h-5 w-5" />
                  </span>
                  <h3 className="text-base font-semibold text-foreground">
                    {feature.title}
                  </h3>
                  <p className="text-sm text-muted-foreground">{feature.desc}</p>
                </Card>
              </Reveal>
            ))}
          </div>

          <Reveal delay={160}>
            <BrandOrbit />
          </Reveal>
        </div>
      </div>
    </section>
  );
}

// Motivo node-graph (assinatura visual). Não interativo.
function BrandOrbit() {
  const satellites = [
    {
      icon: MessagesSquare,
      label: "Atendimento",
      className: "left-1/2 top-0 -translate-x-1/2",
      anim: "animate-float",
    },
    {
      icon: Workflow,
      label: "Fluxos",
      className: "bottom-4 left-0",
      anim: "animate-float-slow",
    },
    {
      icon: Plug,
      label: "Integrações",
      className: "right-0 bottom-4",
      anim: "animate-float",
    },
  ];
  return (
    <div className="relative mx-auto aspect-square w-full max-w-md">
      <div
        className="absolute inset-10 rounded-full bg-emerald-100/60 blur-2xl"
        aria-hidden
      />
      <svg
        viewBox="0 0 400 400"
        className="absolute inset-0 h-full w-full"
        aria-hidden
      >
        <g stroke="#34d399" strokeWidth="2" strokeDasharray="4 6" opacity="0.7">
          <line x1="200" y1="200" x2="200" y2="56" />
          <line x1="200" y1="200" x2="64" y2="330" />
          <line x1="200" y1="200" x2="336" y2="330" />
        </g>
        <g fill="#10b981">
          <circle cx="200" cy="56" r="5" />
          <circle cx="64" cy="330" r="5" />
          <circle cx="336" cy="330" r="5" />
        </g>
      </svg>

      <div className="animate-float-slow absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2">
        <div className="glow-mint flex h-24 w-24 items-center justify-center rounded-[1.75rem] border border-border bg-white">
          <LogoMark className="h-12 w-12" />
        </div>
      </div>

      {satellites.map((sat) => (
        <div
          key={sat.label}
          className={`absolute ${sat.className} ${sat.anim} flex items-center gap-2 rounded-full border border-border bg-card px-3 py-2 shadow-sm`}
        >
          <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-accent text-accent-foreground">
            <sat.icon className="h-4 w-4" />
          </span>
          <span className="text-xs font-medium text-foreground">
            {sat.label}
          </span>
        </div>
      ))}
    </div>
  );
}

function Stats() {
  return (
    <section className="border-y border-border bg-card">
      <div className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl bg-border lg:grid-cols-4">
          {STATS.map((stat) => (
            <div key={stat.label} className="bg-card px-6 py-8 text-center">
              <p className="text-gradient-brand text-4xl font-bold tracking-tight sm:text-5xl">
                {stat.value}
              </p>
              <p className="mt-2 inline-flex items-center gap-1.5 text-sm text-muted-foreground">
                <stat.icon className="h-3.5 w-3.5 text-primary" />
                {stat.label}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function Steps() {
  return (
    <section id="recursos" className="scroll-mt-20">
      <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <Reveal>
          <div className="mx-auto max-w-2xl text-center">
            <h2 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
              Simples. Inteligente. Eficiente.
            </h2>
            <p className="mt-4 text-lg text-muted-foreground">
              Do primeiro fluxo à operação em escala, em três passos.
            </p>
          </div>
        </Reveal>

        <div className="mt-12 grid gap-6 md:grid-cols-3">
          {STEPS.map((step, i) => (
            <Reveal key={step.n} delay={i * 100}>
              <Card className="gradient-border h-full gap-3 p-6">
                <div className="flex items-center justify-between">
                  <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-emerald-400 to-emerald-600 text-white shadow-sm">
                    <step.icon className="h-5 w-5" />
                  </span>
                  <span className="font-mono text-2xl font-bold text-slate-200">
                    {step.n}
                  </span>
                </div>
                <h3 className="text-lg font-semibold text-foreground">
                  {step.title}
                </h3>
                <p className="text-sm text-muted-foreground">{step.desc}</p>
              </Card>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}

function CallToAction() {
  return (
    <section id="precos" className="scroll-mt-20">
      <div className="mx-auto max-w-7xl px-4 pb-20 sm:px-6 lg:px-8">
        <Reveal>
          <div className="grain relative overflow-hidden rounded-[2rem] bg-gradient-to-br from-emerald-600 via-emerald-500 to-emerald-600 px-8 py-16 text-center shadow-xl sm:px-16">
            <div
              className="pointer-events-none absolute -right-16 -top-16 h-64 w-64 rounded-full bg-white/15 blur-2xl"
              aria-hidden
            />
            <div
              className="pointer-events-none absolute -bottom-20 -left-10 h-64 w-64 rounded-full bg-emerald-300/30 blur-3xl"
              aria-hidden
            />
            <div className="relative z-10">
              <h2 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
                Pronto para automatizar com agentes?
              </h2>
              <p className="mx-auto mt-4 max-w-xl text-lg text-emerald-50">
                Converse com nosso time e veja a Napse operando nos seus fluxos em
                uma demonstração personalizada.
              </p>
              <div className="mt-8 flex flex-wrap justify-center gap-3">
                <Button
                  render={<Link href="/login" />}
                  size="lg"
                  variant="secondary"
                  className="h-12 rounded-xl bg-white px-6 text-sm font-semibold text-emerald-700 shadow-lg hover:bg-emerald-50"
                >
                  Agende demonstração
                  <ArrowRight className="h-4 w-4" />
                </Button>
                <Button
                  render={<Link href="/login" />}
                  size="lg"
                  variant="outline"
                  className="h-12 rounded-xl border-white/40 bg-transparent px-6 text-sm font-semibold text-white hover:bg-white/10 hover:text-white"
                >
                  Entrar na plataforma
                </Button>
              </div>
            </div>
          </div>
        </Reveal>
      </div>
    </section>
  );
}
