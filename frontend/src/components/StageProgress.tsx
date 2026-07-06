import { motion } from "framer-motion";
import {
  FileSearch,
  FileText,
  Radar,
  Building2,
  Wand2,
  FileDown,
  CheckCircle2,
  AlertTriangle,
} from "lucide-react";
import type { ProcessingStage } from "@/lib/types";
import { cn } from "@/lib/utils";

const STAGES: {
  key: ProcessingStage;
  label: string;
  icon: typeof FileSearch;
}[] = [
  { key: "reading_resume", label: "Reading Resume", icon: FileText },
  { key: "reading_jd", label: "Reading Job Description", icon: FileSearch },
  { key: "analyzing_ats", label: "Analyzing ATS Keywords", icon: Radar },
  { key: "researching_company", label: "Researching Company", icon: Building2 },
  { key: "optimizing_resume", label: "Optimizing Resume", icon: Wand2 },
  { key: "generating_pdf", label: "Generating PDF", icon: FileDown },
];

const ORDER: ProcessingStage[] = [
  "queued",
  ...STAGES.map((s) => s.key),
  "completed",
  "failed",
];

export default function StageProgress({
  status,
  message,
}: {
  status: ProcessingStage;
  message: string;
}) {
  const currentIndex = ORDER.indexOf(status);

  return (
    <div className="space-y-3">
      {STAGES.map((stage, i) => {
        const stageIndex = ORDER.indexOf(stage.key);
        const done = currentIndex > stageIndex;
        const active = currentIndex === stageIndex;
        const failed = status === "failed" && active;
        const Icon = stage.icon;
        return (
          <div key={stage.key} className="flex items-center gap-4">
            <div className="relative">
              {active && !failed && (
                <span className="absolute inset-0 animate-pulse-ring rounded-full bg-accent/40" />
              )}
              <div
                className={cn(
                  "relative grid h-10 w-10 place-items-center rounded-full border transition",
                  done && "border-emerald-200 bg-emerald-100 text-emerald-600",
                  active &&
                    !failed &&
                    "border-accent bg-accent text-white shadow-glow",
                  !done && !active && "border-slate-200 bg-white text-ink-muted",
                  failed && "border-rose-200 bg-rose-100 text-rose-500"
                )}
              >
                {done ? (
                  <CheckCircle2 className="h-5 w-5" />
                ) : failed ? (
                  <AlertTriangle className="h-5 w-5" />
                ) : (
                  <Icon className="h-5 w-5" />
                )}
              </div>
            </div>
            <div className="flex-1">
              <p
                className={cn(
                  "text-sm font-semibold transition",
                  done && "text-ink-soft",
                  active && !failed && "text-accent-700",
                  !done && !active && "text-ink-muted",
                  failed && "text-rose-600"
                )}
              >
                {stage.label}
              </p>
              {active && (
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="text-xs text-ink-muted"
                >
                  {message}
                </motion.p>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
