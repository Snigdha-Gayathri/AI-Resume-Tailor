import * as React from "react";
import { cn } from "@/lib/utils";

type Tone = "accent" | "green" | "amber" | "red" | "slate" | "blue";

const tones: Record<Tone, string> = {
  accent: "bg-accent/10 text-accent-700 border-accent/20",
  green: "bg-emerald-50 text-emerald-700 border-emerald-200",
  amber: "bg-amber-50 text-amber-700 border-amber-200",
  red: "bg-rose-50 text-rose-700 border-rose-200",
  slate: "bg-slate-100 text-ink-soft border-slate-200",
  blue: "bg-sky-50 text-sky-700 border-sky-200",
};

export function Badge({
  tone = "slate",
  className,
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & { tone?: Tone }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium",
        tones[tone],
        className
      )}
      {...props}
    />
  );
}
