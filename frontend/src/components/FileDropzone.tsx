import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { motion } from "framer-motion";
import { UploadCloud, FileCheck2, X, FileText } from "lucide-react";
import { cn, formatBytes } from "@/lib/utils";

export type DropKind = "resume" | "jd";

const ACCEPT: Record<DropKind, { ext: string[]; label: string }> = {
  resume: { ext: [".pdf", ".docx"], label: "PDF or DOCX" },
  jd: { ext: [".pdf", ".txt"], label: "PDF or TXT" },
};

interface FileDropzoneProps {
  kind: DropKind;
  file: File | null;
  onFile: (file: File) => void;
  onRemove: () => void;
}

export default function FileDropzone({
  kind,
  file,
  onFile,
  onRemove,
}: FileDropzoneProps) {
  const cfg = ACCEPT[kind];

  const onDrop = useCallback(
    (accepted: File[]) => {
      if (accepted[0]) onFile(accepted[0]);
    },
    [onFile]
  );

  const { getRootProps, getInputProps, isDragActive, fileRejections } =
    useDropzone({
      onDrop,
      accept: {
        "application/pdf": [".pdf"],
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
          [".docx"],
        "text/plain": [".txt"],
      },
      multiple: false,
      maxSize: 30 * 1024 * 1024,
    });

  if (file) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between rounded-2xl border border-emerald-200 bg-emerald-50/60 p-4"
      >
        <div className="flex items-center gap-3">
          <span className="grid h-10 w-10 place-items-center rounded-xl bg-emerald-100 text-emerald-600">
            <FileCheck2 className="h-5 w-5" />
          </span>
          <div>
            <p className="text-sm font-semibold text-ink">{file.name}</p>
            <p className="text-xs text-ink-muted">{formatBytes(file.size)}</p>
          </div>
        </div>
        <button
          onClick={onRemove}
          className="grid h-8 w-8 place-items-center rounded-lg text-ink-muted transition hover:bg-rose-50 hover:text-rose-500"
          aria-label="Remove file"
        >
          <X className="h-4 w-4" />
        </button>
      </motion.div>
    );
  }

  return (
    <div
      {...getRootProps()}
      className={cn(
        "group cursor-pointer rounded-2xl border-2 border-dashed p-6 text-center transition",
        isDragActive
          ? "border-accent bg-accent/5"
          : "border-slate-200 bg-surface-soft hover:border-accent/50 hover:bg-accent/5"
      )}
    >
      <input {...getInputProps()} />
      <div className="mx-auto mb-3 grid h-12 w-12 place-items-center rounded-2xl bg-white text-accent-600 shadow-soft transition group-hover:scale-105">
        {isDragActive ? (
          <UploadCloud className="h-6 w-6" />
        ) : (
          <FileText className="h-6 w-6" />
        )}
      </div>
      <p className="text-sm font-semibold text-ink">
        {isDragActive ? "Drop to upload" : "Drag & drop or click to browse"}
      </p>
      <p className="mt-1 text-xs text-ink-muted">
        Supported: {cfg.label}
      </p>
      {fileRejections.length > 0 && (
        <p className="mt-2 text-xs font-medium text-rose-500">
          {fileRejections[0].errors[0]?.message ||
            "Unsupported or too large file."}
        </p>
      )}
    </div>
  );
}
