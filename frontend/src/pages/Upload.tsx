import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Sparkles, ArrowRight, Info } from "lucide-react";
import FileDropzone from "@/components/FileDropzone";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";

export default function Upload() {
  const navigate = useNavigate();
  const [resume, setResume] = useState<File | null>(null);
  const [jd, setJd] = useState<File | null>(null);
  const [jobTitle, setJobTitle] = useState("");
  const [company, setCompany] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canSubmit = resume !== null && !loading;

  async function handleSubmit() {
    if (!resume) return;
    setLoading(true);
    setError(null);
    try {
      const { job_id } = await api.processResume({
        resume,
        jd,
        jobTitleHint: jobTitle,
        companyHint: company,
      });
      navigate(`/processing?job=${job_id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
      setLoading(false);
    }
  }

  return (
    <div className="container-page max-w-3xl py-12">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8 text-center"
      >
        <span className="chip mb-3">
          <Sparkles className="h-3.5 w-3.5 text-accent" /> Step 1 — Upload
        </span>
        <h1 className="text-3xl font-extrabold tracking-tight text-ink">
          Upload your resume &amp; job description
        </h1>
        <p className="mx-auto mt-2 max-w-xl text-ink-muted">
          We keep your exact formatting and hyperlinks. Only the wording is
          tailored to the role.
        </p>
      </motion.div>

      <div className="space-y-6">
        <div>
          <label className="mb-2 block text-sm font-semibold text-ink">
            Resume <span className="text-rose-500">*</span>
          </label>
          <FileDropzone kind="resume" file={resume} onFile={setResume} onRemove={() => setResume(null)} />
        </div>

        <div>
          <label className="mb-2 block text-sm font-semibold text-ink">
            Job Description{" "}
            <span className="font-normal text-ink-muted">(optional)</span>
          </label>
          <FileDropzone kind="jd" file={jd} onFile={setJd} onRemove={() => setJd(null)} />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-2 block text-sm font-semibold text-ink">
              Target Job Title
            </label>
            <Input
              placeholder="e.g. Senior Software Engineer"
              value={jobTitle}
              onChange={(e) => setJobTitle(e.target.value)}
            />
          </div>
          <div>
            <label className="mb-2 block text-sm font-semibold text-ink">
              Company <span className="font-normal text-ink-muted">(optional)</span>
            </label>
            <Input
              placeholder="e.g. Acme Corp"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
            />
          </div>
        </div>

        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {error}
          </div>
        )}

        <div className="flex items-center gap-2 rounded-xl border border-accent/20 bg-accent/5 px-4 py-3 text-sm text-ink-soft">
          <Info className="h-4 w-4 shrink-0 text-accent" />
          Files are processed temporarily and never stored permanently.
        </div>

        <Button
          size="lg"
          className="w-full"
          disabled={!canSubmit}
          onClick={handleSubmit}
        >
          {loading ? "Starting..." : "Tailor my resume"}
          {!loading && <ArrowRight className="h-4 w-4" />}
        </Button>
      </div>
    </div>
  );
}
