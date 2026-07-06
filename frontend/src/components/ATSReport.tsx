import { motion } from "framer-motion";
import {
  CheckCircle2,
  AlertTriangle,
  Lightbulb,
  Download,
  Target,
  TrendingUp,
} from "lucide-react";
import type { ATSReport as ATSReportType } from "@/lib/types";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import ScoreRing from "@/components/ScoreRing";
import { cn } from "@/lib/utils";

function KeywordCloud({ items }: { items: ATSReportType["keyword_cloud"] }) {
  return (
    <div className="flex flex-wrap gap-2">
      {items.slice(0, 28).map((k) => {
        const size = 12 + Math.round(k.coverage * 8);
        return (
          <span
            key={k.keyword}
            className={cn(
              "rounded-full border px-3 py-1 font-medium transition",
              k.coverage > 0
                ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                : "border-slate-200 bg-white text-ink-muted"
            )}
            style={{ fontSize: size }}
          >
            {k.keyword}
          </span>
        );
      })}
    </div>
  );
}

export default function ATSReportView({
  report,
  jobId,
}: {
  report: ATSReportType;
  jobId?: string;
}) {
  return (
    <div className="space-y-5">
      {/* Headline scores */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card className="flex flex-col items-center justify-center p-6">
          <ScoreRing value={report.ats_score} />
          <p className="mt-2 text-sm text-ink-muted">
            Overall compatibility
          </p>
        </Card>

        <Card className="p-6">
          <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-ink">
            <Target className="h-4 w-4 text-accent" /> Keyword Match
          </div>
          <div className="mb-2 flex items-end gap-1">
            <span className="text-4xl font-extrabold text-ink">
              {Math.round(report.keyword_match_pct)}
            </span>
            <span className="mb-1 text-ink-muted">%</span>
          </div>
          <Progress value={report.keyword_match_pct / 100} />
          <p className="mt-3 text-xs text-ink-muted">
            {report.matched_keywords.length} matched ·{" "}
            {report.missing_keywords.length} missing
          </p>
        </Card>

        <Card className="p-6">
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-ink">
            <TrendingUp className="h-4 w-4 text-accent" /> Summary
          </div>
          <p className="text-sm leading-relaxed text-ink-soft">
            {report.improvement_summary}
          </p>
          {report.generated_by_ai && (
            <Badge tone="blue" className="mt-3">
              AI-generated analysis
            </Badge>
          )}
        </Card>
      </div>

      {/* Keywords */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Matched Keywords</CardTitle>
          </CardHeader>
          <CardContent>
            {report.matched_keywords.length ? (
              <div className="flex flex-wrap gap-2">
                {report.matched_keywords.slice(0, 24).map((k) => (
                  <Badge key={k} tone="green">
                    {k}
                  </Badge>
                ))}
              </div>
            ) : (
              <p className="text-sm text-ink-muted">No strong keyword matches yet.</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base text-amber-700">
              Missing Keywords
            </CardTitle>
          </CardHeader>
          <CardContent>
            {report.missing_keywords.length ? (
              <div className="flex flex-wrap gap-2">
                {report.missing_keywords.slice(0, 24).map((k) => (
                  <Badge key={k} tone="amber">
                    {k}
                  </Badge>
                ))}
              </div>
            ) : (
              <p className="text-sm text-ink-muted">
                Great — no critical gaps detected.
              </p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Strengths & Weaknesses */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base text-emerald-700">
              <CheckCircle2 className="h-4 w-4" /> Strengths
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {report.strengths.map((s, i) => (
                <li key={i} className="flex gap-2 text-sm text-ink-soft">
                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-400" />
                  {s}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-base text-amber-700">
              <AlertTriangle className="h-4 w-4" /> Weaknesses
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {report.weaknesses.map((w, i) => (
                <li key={i} className="flex gap-2 text-sm text-ink-soft">
                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-400" />
                  {w}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>

      {/* Suggestions */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Lightbulb className="h-4 w-4 text-accent" /> Improvement Suggestions
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {report.suggestions.map((s, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="rounded-xl border border-slate-100 bg-surface-soft p-3 text-sm text-ink-soft"
            >
              {s.section && (
                <Badge tone="accent" className="mb-1.5">
                  {s.section}
                </Badge>
              )}
              <p>{s.suggestion}</p>
            </motion.div>
          ))}
        </CardContent>
      </Card>

      {/* Section strength + keyword cloud */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Section Strength</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {report.section_strengths.map((sec) => (
              <div key={sec.section}>
                <div className="mb-1 flex justify-between text-sm">
                  <span className="font-medium text-ink">{sec.section}</span>
                  <span className="text-ink-muted">
                    {Math.round(sec.score)}
                  </span>
                </div>
                <Progress value={sec.score / 100} />
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Keyword Heatmap</CardTitle>
          </CardHeader>
          <CardContent>
            <KeywordCloud items={report.keyword_cloud} />
          </CardContent>
        </Card>
      </div>

      {jobId && (
        <div className="flex justify-end">
          <a href={api.downloadUrl(jobId, "ats")} target="_blank" rel="noreferrer">
            <button className="btn-accent">
              <Download className="h-4 w-4" /> Download ATS Report (PDF)
            </button>
          </a>
        </div>
      )}
    </div>
  );
}
