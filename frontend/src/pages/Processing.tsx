import { useEffect } from "react";
import { useSearchParams, useNavigate, Link } from "react-router-dom";
import { motion } from "framer-motion";
import { CheckCircle2, AlertTriangle, ArrowRight, Loader2 } from "lucide-react";
import { useJob } from "@/hooks/useJob";
import StageProgress from "@/components/StageProgress";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";

export default function Processing() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const jobId = params.get("job") || undefined;
  const { job, isLoading, isError, error } = useJob(jobId);

  const status = job?.status ?? "queued";
  const progress = job?.progress ?? 0;

  // Auto-advance to the preview once completed (small delay for the animation).
  useEffect(() => {
    if (status === "completed" && jobId) {
      const t = setTimeout(() => navigate(`/preview?job=${jobId}`), 900);
      return () => clearTimeout(t);
    }
  }, [status, jobId, navigate]);

  return (
    <div className="container-page max-w-2xl py-14">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="rounded-3xl border border-slate-100 bg-white p-8 shadow-soft"
      >
        <div className="mb-6 flex items-center gap-3">
          {status === "failed" ? (
            <span className="grid h-11 w-11 place-items-center rounded-2xl bg-rose-100 text-rose-500">
              <AlertTriangle className="h-6 w-6" />
            </span>
          ) : status === "completed" ? (
            <span className="grid h-11 w-11 place-items-center rounded-2xl bg-emerald-100 text-emerald-500">
              <CheckCircle2 className="h-6 w-6" />
            </span>
          ) : (
            <span className="grid h-11 w-11 place-items-center rounded-2xl bg-accent/10 text-accent">
              <Loader2 className="h-6 w-6 animate-spin" />
            </span>
          )}
          <div>
            <h1 className="text-xl font-extrabold text-ink">
              {status === "failed"
                ? "Processing failed"
                : status === "completed"
                  ? "Resume tailored!"
                  : "Tailoring your resume"}
            </h1>
            <p className="text-sm text-ink-muted">
              {status === "failed"
                ? "Something went wrong while processing your files."
                : "Our AI is rewriting your content while preserving your design."}
            </p>
          </div>
        </div>

        <Progress value={progress} className="mb-7" />

        {status !== "failed" && (
          <StageProgress status={status} message={job?.stage_message || ""} />
        )}

        {status === "failed" && (
          <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {job?.error || error?.message || "Unknown error."}
          </div>
        )}

        {status === "completed" && (
          <div className="mt-7 flex flex-wrap gap-3">
            <Button onClick={() => navigate(`/preview?job=${jobId}`)}>
              View tailored resume <ArrowRight className="h-4 w-4" />
            </Button>
            <Button variant="ghost" onClick={() => navigate(`/ats?job=${jobId}`)}>
              View ATS report
            </Button>
          </div>
        )}

        {status === "failed" && (
          <div className="mt-7">
            <Link to="/upload">
              <Button>Try again</Button>
            </Link>
          </div>
        )}
      </motion.div>

      {isError && (
        <p className="mt-4 text-center text-sm text-rose-600">
          Could not reach the server. Is the backend running on port 8000?
        </p>
      )}
    </div>
  );
}
