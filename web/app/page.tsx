import Link from "next/link";

function Badge({ children }: { children: React.ReactNode }) {
  return (
    <span className="inline-flex items-center rounded-full border border-white/10 bg-panel px-3 py-1 text-xs font-medium text-white/70">
      {children}
    </span>
  );
}

function UseCase({
  title,
  body,
}: {
  title: string;
  body: string;
}) {
  return (
    <div className="rounded-xl border border-white/10 bg-panel p-6 transition-colors hover:border-accent/40">
      <h3 className="text-base font-semibold text-white">{title}</h3>
      <p className="mt-2 text-sm leading-relaxed text-white/60">{body}</p>
    </div>
  );
}

export default function Home() {
  return (
    <main className="mx-auto max-w-5xl px-6 py-16 sm:py-24">
      {/* Nav */}
      <nav className="mb-20 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-accent shadow-[0_0_12px_#00E599]" />
          <span className="font-mono text-sm font-semibold tracking-tight">
            Agent<span className="text-accent">CFO</span>
          </span>
        </div>
        <Link
          href="/dashboard"
          className="rounded-md border border-accent/40 bg-accent/10 px-4 py-2 text-sm font-medium text-accent transition-colors hover:bg-accent/20"
        >
          Live Dashboard →
        </Link>
      </nav>

      {/* Hero */}
      <section className="text-center">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-white/10 bg-panel px-4 py-1.5 text-xs text-white/50">
          <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-accent" />
          Autonomous finance, under policy
        </div>
        <h1 className="mx-auto max-w-3xl text-4xl font-bold leading-[1.1] tracking-tight sm:text-6xl">
          The spend-governor for
          <br />
          <span className="text-accent">autonomous agents.</span>
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-base leading-relaxed text-white/60 sm:text-lg">
          Every company is told to deploy AI agents. None will let one touch
          their money. Agent CFO is the control layer that makes it safe — an
          agent that earns, spends, and reinvests inside a policy it cannot
          exceed, with every dollar logged and anything over cap escalated to a
          human.
        </p>

        <div className="mt-8 flex items-center justify-center gap-3">
          <Link
            href="/dashboard"
            className="rounded-md bg-accent px-6 py-3 text-sm font-semibold text-base transition-transform hover:scale-[1.02]"
          >
            Watch it run live
          </Link>
          <a
            href="#how"
            className="rounded-md border border-white/15 px-6 py-3 text-sm font-medium text-white/80 transition-colors hover:bg-white/5"
          >
            How it works
          </a>
        </div>
      </section>

      {/* Honest anchor */}
      <section className="mt-20">
        <blockquote className="mx-auto max-w-3xl rounded-2xl border border-accent/25 bg-accent/[0.06] p-8 text-center">
          <p className="font-mono text-lg font-semibold leading-relaxed text-accent sm:text-2xl">
            &ldquo;It doesn&rsquo;t promise profit. It promises you&rsquo;ll
            never eat a loss you didn&rsquo;t authorize.&rdquo;
          </p>
        </blockquote>
      </section>

      {/* Use cases */}
      <section id="how" className="mt-20">
        <h2 className="mb-2 text-center text-sm font-semibold uppercase tracking-widest text-white/40">
          Enterprise control, three ways
        </h2>
        <div className="mt-8 grid gap-4 sm:grid-cols-3">
          <UseCase
            title="Autonomous procurement"
            body="Self-provisioning infrastructure under a hard budget cap. The agent spins up what it needs and stops at the ceiling — no runaway bills."
          />
          <UseCase
            title="FinOps / SaaS governance"
            body="Kills zombie subscriptions and gates every new one. Spend that isn't justified inside policy never gets approved."
          />
          <UseCase
            title="Accounts-payable automation"
            body="Pays invoices under threshold automatically, escalates anything above to a human. Fast where it's safe, gated where it counts."
          />
        </div>
      </section>

      {/* Pipeline */}
      <section className="mt-20 rounded-2xl border border-white/10 bg-panel p-8">
        <h2 className="mb-6 text-center text-sm font-semibold uppercase tracking-widest text-white/40">
          Every dollar passes the gate
        </h2>
        <div className="flex flex-wrap items-center justify-center gap-2 font-mono text-xs sm:text-sm">
          {["REASON", "GUARD", "EARN", "SPEND", "REINVEST"].map((step, i) => (
            <div key={step} className="flex items-center gap-2">
              <span className="rounded-md border border-white/10 bg-base px-3 py-2 text-white/80">
                {step}
              </span>
              {i < 4 && <span className="text-accent">→</span>}
            </div>
          ))}
        </div>
      </section>

      {/* Stack badges */}
      <section className="mt-16 flex flex-wrap items-center justify-center gap-3">
        <Badge>Reasons on NVIDIA Nemotron</Badge>
        <Badge>Guarded by NemoClaw safety</Badge>
        <Badge>Settles on Stripe</Badge>
      </section>

      {/* Footer */}
      <footer className="mt-20 border-t border-white/10 pt-8 text-center text-xs text-white/40">
        Agent CFO · Claude Code Accelerated Business Hackathon · Anthropic ×
        NVIDIA × Stripe
      </footer>
    </main>
  );
}
