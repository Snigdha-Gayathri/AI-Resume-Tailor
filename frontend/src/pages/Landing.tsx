import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Sparkles,
  ShieldCheck,
  Link2,
  Gauge,
  Wand2,
  Layers,
  Lock,
  ArrowRight,
  FileText,
  BrainCircuit,
} from "lucide-react";
import FeatureCard from "@/components/FeatureCard";
import AnimatedHero from "@/components/AnimatedHero";
import { Button } from "@/components/ui/button";

const features = [
  {
    icon: Layers,
    title: "Design Preserved",
    description:
      "Fonts, spacing, margins, tables, columns, colors and bullet styles stay exactly as you uploaded them.",
  },
  {
    icon: Link2,
    title: "Hyperlinks Intact",
    description:
      "LinkedIn, GitHub, portfolios and emails remain clickable and embedded correctly in both preview and PDF.",
  },
  {
    icon: Gauge,
    title: "ATS Optimization",
    description:
      "Natural keyword injection and stronger action verbs improve ATS scores without robotic keyword stuffing.",
  },
  {
    icon: Wand2,
    title: "Intelligent Rewriting",
    description:
      "The AI rewrites only existing content — no fabricated companies, dates, or achievements.",
  },
  {
    icon: BrainCircuit,
    title: "Multi-Provider AI",
    description:
      "Swap between OpenAI, Claude, Gemini or Ollama via environment variables. One modular interface.",
  },
  {
    icon: Lock,
    title: "Privacy First",
    description:
      "Uploaded files are processed temporarily in memory and deleted immediately after completion.",
  },
];

const steps = [
  { n: "01", title: "Upload", text: "Drop your resume (PDF/DOCX) and the job description (PDF/TXT)." },
  { n: "02", title: "Analyze", text: "We parse both documents and extract ATS keywords and structure." },
  { n: "03", title: "Tailor", text: "The AI rewrites your content line-by-line while preserving layout." },
  { n: "04", title: "Download", text: "Get a pixel-faithful PDF (and DOCX) plus a detailed ATS report." },
];

export default function Landing() {
  return (
    <div className="container-page">
      {/* Hero */}
      <section className="grid items-center gap-10 py-14 lg:grid-cols-2 lg:py-20">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <span className="chip mb-5">
            <Sparkles className="h-3.5 w-3.5 text-accent" />
            AI-powered resume tailoring
          </span>
          <h1 className="text-4xl font-extrabold leading-tight tracking-tight text-ink sm:text-5xl">
            Tailor your resume to every job.
            <br />
            <span className="gradient-text">Keep your design.</span>
          </h1>
          <p className="mt-5 max-w-xl text-lg text-ink-soft">
            ResumeTailor AI rewrites your experience to match each role while
            preserving fonts, layout, and every hyperlink — boosting ATS
            compatibility without sounding robotic.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link to="/upload">
              <Button size="lg">
                <FileText className="h-5 w-5" /> Tailor my resume
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to="/settings">
              <Button variant="ghost" size="lg">
                Configure AI
              </Button>
            </Link>
          </div>
          <div className="mt-8 flex flex-wrap gap-2 text-xs text-ink-muted">
            <span className="chip">
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-500" />
              Hyperlinks preserved
            </span>
            <span className="chip">
              <Layers className="h-3.5 w-3.5 text-accent" />
              PDF &amp; DOCX
            </span>
            <span className="chip">
              <Gauge className="h-3.5 w-3.5 text-accent" />
              ATS-optimized
            </span>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6 }}
          className="relative"
        >
          <div className="absolute inset-0 -z-10 rounded-[2.5rem] bg-gradient-to-br from-accent/20 via-accent/5 to-transparent blur-2xl" />
          <AnimatedHero />
        </motion.div>
      </section>

      {/* Features */}
      <section className="py-10">
        <div className="mb-8 text-center">
          <h2 className="text-3xl font-extrabold tracking-tight text-ink">
            Built for document fidelity
          </h2>
          <p className="mx-auto mt-2 max-w-2xl text-ink-muted">
            The highest priority is preserving your resume exactly — only the
            wording changes.
          </p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <FeatureCard key={f.title} {...f} />
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="py-10">
        <div className="mb-8 text-center">
          <h2 className="text-3xl font-extrabold tracking-tight text-ink">
            How it works
          </h2>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((s) => (
            <div
              key={s.n}
              className="rounded-2xl border border-slate-100 bg-white p-5 shadow-soft"
            >
              <span className="text-2xl font-extrabold text-accent/30">
                {s.n}
              </span>
              <h3 className="mt-1 text-base font-bold text-ink">{s.title}</h3>
              <p className="mt-1 text-sm text-ink-muted">{s.text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA band */}
      <section className="py-12">
        <div className="relative overflow-hidden rounded-3xl bg-ink px-8 py-12 text-center sm:px-16">
          <div className="absolute -right-10 -top-10 h-40 w-40 rounded-full bg-accent/30 blur-3xl" />
          <div className="absolute -bottom-10 -left-10 h-40 w-40 rounded-full bg-accent/20 blur-3xl" />
          <h2 className="relative text-3xl font-extrabold text-white">
            Ready to beat the ATS?
          </h2>
          <p className="relative mx-auto mt-2 max-w-xl text-slate-300">
            Upload your resume and a job description — get a tailored,
            design-perfect resume in minutes.
          </p>
          <Link to="/upload" className="relative mt-6 inline-block">
            <Button size="lg">
              Get started <ArrowRight className="h-4 w-4" />
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
