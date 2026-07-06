import { useSearchParams, useNavigate, Link } from "react-router-dom";
import { Loader2, FileWarning, ArrowRight } from "lucide-react";
import { useJob } from "@/hooks/useJob";
import ResumePreview from "@/components/ResumePreview";
import { Button } from "@/components/ui/button";

export default function Preview() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const jobId = params.get("job") || undefined;
  const { job, isLoading, isError } = useJob(jobId);

  if (isLoading || !job) {
    return (
      <div className="container-page flex min-h-[50vh] flex-col items-center justify-center gap-3 text-ink-muted">
        <Loader2 className="h-8 w-8 animate-spin text-accent" />
        <p>Loading your tailored resume…</p>
      </div>
    );
  }

  if (job.status === "failed") {
    return (
      <div className="container-page flex min-h-[50vh] flex-col items-center justify-center gap-3">
        <FileWarning className="h-10 w-10 text-rose-500" />
        <p className="text-ink-soft">This job failed to process.</p>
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
            Your tailored resume
          </h1>
          <p className="text-sm text-ink-muted">
            Same design, smarter wording. Review the changes below.
          </p>
        </div>
        <Button variant="outline" onClick={() => navigate(`/ats?job=${jobId}`)}>
          View ATS report <ArrowRight className="h-4 w-4" />
        </Button>
      </div>

      <ResumePreview job={job} />
    </div>
  );
}
