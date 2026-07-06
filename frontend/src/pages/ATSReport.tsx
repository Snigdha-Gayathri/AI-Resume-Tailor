import { useSearchParams, useNavigate, Link } from "react-router-dom";
import { Loader2, FileWarning, ArrowLeft } from "lucide-react";
import { useJob } from "@/hooks/useJob";
import ATSReportView from "@/components/ATSReport";
import { Button } from "@/components/ui/button";

export default function ATSReportPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const jobId = params.get("job") || undefined;
  const { job, isLoading, isError } = useJob(jobId);

  if (isLoading || !job) {
    return (
      <div className="container-page flex min-h-[50vh] flex-col items-center justify-center gap-3 text-ink-muted">
        <Loader2 className="h-8 w-8 animate-spin text-accent" />
        <p>Loading ATS analysis…</p>
      </div>
    );
  }

  if (job.status === "failed" || !job.ats_report) {
    return (
      <div className="container-page flex min-h-[50vh] flex-col items-center justify-center gap-3">
        <FileWarning className="h-10 w-10 text-rose-500" />
        <p className="text-ink-soft">No ATS report available for this job.</p>
        <Link to="/upload">
          <Button>Try again</Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="container-page max-w-6xl py-10">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-ink">
            ATS Compatibility Report
          </h1>
          <p className="text-sm text-ink-muted">
            How well your tailored resume matches the job description.
          </p>
        </div>
        <Button variant="ghost" onClick={() => navigate(`/preview?job=${jobId}`)}>
          <ArrowLeft className="h-4 w-4" /> Back to resume
        </Button>
      </div>

      <ATSReportView report={job.ats_report} jobId={jobId} />
    </div>
  );
}
