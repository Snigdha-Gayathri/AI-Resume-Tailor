import { useState } from "react";
import { motion } from "framer-motion";
import {
  Download,
  FileText,
  FileDown,
  ZoomIn,
  ZoomOut,
  AlignLeft,
  LayoutPanelLeft,
  ArrowRight,
} from "lucide-react";
import type { JobStatus } from "@/lib/types";
import { api } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { cn, clamp } from "@/lib/utils";

type ViewMode = "text" | "pages";

export default function ResumePreview({ job }: { job: JobStatus }) {
  const [view, setView] = useState<ViewMode>("text");
  const [onlyChanges, setOnlyChanges] = useState(false);
  const [zoom, setZoom] = useState(1);

  const hasPages =
    job.original_pages > 0 && job.tailored_pages > 0;
  const changedCount = job.preview.filter((p) => p.changed).length;

  const lines = onlyChanges
    ? job.preview.filter((p) => p.changed)
    : job.preview;

  return (
    <div className="space-y-4">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1">
          <button
            onClick={() => setView("text")}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-medium transition",
              view === "text"
                ? "bg-accent text-white"
                : "text-ink-soft hover:bg-slate-100"
            )}
          >
            <AlignLeft className="h-4 w-4" /> Text
          </button>
          <button
            onClick={() => setView("pages")}
            disabled={!hasPages}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-medium transition disabled:opacity-40",
              view === "pages"
                ? "bg-accent text-white"
                : "text-ink-soft hover:bg-slate-100"
            )}
          >
            <LayoutPanelLeft className="h-4 w-4" /> Pages
          </button>
        </div>

        <div className="flex items-center gap-2">
          {view === "text" && (
            <label className="flex items-center gap-2 text-sm text-ink-muted">
              <input
                type="checkbox"
                checked={onlyChanges}
                onChange={(e) => setOnlyChanges(e.target.checked)}
                className="h-4 w-4 accent-accent"
              />
              Only changes
            </label>
          )}
          {view === "pages" && (
            <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1">
              <button
                onClick={() => setZoom((z) => clamp(z - 0.15, 0.5, 2))}
                className="grid h-8 w-8 place-items-center rounded-lg text-ink-soft hover:bg-slate-100"
              >
                <ZoomOut className="h-4 w-4" />
              </button>
              <span className="w-12 text-center text-xs font-medium text-ink-soft">
                {Math.round(zoom * 100)}%
              </span>
              <button
                onClick={() => setZoom((z) => clamp(z + 0.15, 0.5, 2))}
                className="grid h-8 w-8 place-items-center rounded-lg text-ink-soft hover:bg-slate-100"
              >
                <ZoomIn className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Body */}
      {view === "text" ? (
        <div className="overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-soft">
          <div className="grid grid-cols-2 border-b border-slate-100 bg-surface-soft text-xs font-semibold uppercase tracking-wide text-ink-muted">
            <div className="px-4 py-3">Original</div>
            <div className="border-l border-slate-100 px-4 py-3">
              Tailored
            </div>
          </div>
          <div className="max-h-[60vh] overflow-y-auto">
            {lines.map((line, i) => (
              <div
                key={i}
                className={cn(
                  "grid grid-cols-2 border-b border-slate-50 text-sm",
                  line.changed && "bg-accent/[0.04]"
                )}
              >
                <div className="px-4 py-2.5 text-ink-muted">
                  {line.original || " "}
                </div>
                <div
                  className={cn(
                    "border-l border-slate-100 px-4 py-2.5",
                    line.changed ? "text-ink" : "text-ink-soft"
                  )}
                >
                  {line.tailored || " "}
                  {line.changed && (
                    <ArrowRight className="ml-1 inline h-3.5 w-3.5 text-accent" />
                  )}
                </div>
              </div>
            ))}
            {lines.length === 0 && (
              <p className="p-6 text-center text-sm text-ink-muted">
                No changes to display.
              </p>
            )}
          </div>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {(["original", "tailored"] as const).map((side) => (
            <div
              key={side}
              className="rounded-2xl border border-slate-100 bg-surface-soft p-3"
            >
              <p className="mb-2 px-1 text-xs font-semibold uppercase tracking-wide text-ink-muted">
                {side === "original" ? "Original" : "Tailored"}
              </p>
              <div
                className="space-y-3 overflow-y-auto rounded-xl bg-white p-2"
                style={{ maxHeight: "60vh" }}
              >
                {Array.from({
                  length: side === "original"
                    ? job.original_pages
                    : job.tailored_pages,
                }).map((_, p) => (
                  <img
                    key={p}
                    src={api.previewUrl(job.job_id, side, p)}
                    alt={`${side} page ${p + 1}`}
                    className="w-full rounded-lg border border-slate-100 shadow-sm"
                    style={{ transform: `scale(${zoom})`, transformOrigin: "top" }}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Downloads */}
      <div className="flex flex-wrap items-center gap-3">
        <span className="text-sm text-ink-muted">
          {changedCount} of {job.preview.length} lines tailored
        </span>
        <div className="ml-auto flex flex-wrap gap-2">
          {job.downloads.pdf && (
            <a href={api.downloadUrl(job.job_id, "pdf")} target="_blank" rel="noreferrer">
              <Button>
                <FileDown className="h-4 w-4" /> Download PDF
              </Button>
            </a>
          )}
          {job.downloads.docx && (
            <a href={api.downloadUrl(job.job_id, "docx")} target="_blank" rel="noreferrer">
              <Button variant="ghost">
                <FileText className="h-4 w-4" /> Download DOCX
              </Button>
            </a>
          )}
          <a href={api.downloadUrl(job.job_id, "ats")} target="_blank" rel="noreferrer">
            <Button variant="outline">
              <Download className="h-4 w-4" /> ATS Report
            </Button>
          </a>
        </div>
      </div>
    </div>
  );
}
