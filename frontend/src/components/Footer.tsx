import { Link } from "react-router-dom";
import { Sparkles, Github } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t border-slate-100 bg-white">
      <div className="container-page flex flex-col items-center justify-between gap-4 py-8 sm:flex-row">
        <div className="flex items-center gap-2 text-sm text-ink-muted">
          <Sparkles className="h-4 w-4 text-accent" />
          <span>
            ResumeTailor AI — preserve your design, beat the ATS.
          </span>
        </div>
        <div className="flex items-center gap-5 text-sm text-ink-muted">
          <Link to="/upload" className="hover:text-accent">
            Tailor
          </Link>
          <Link to="/settings" className="hover:text-accent">
            Settings
          </Link>
          <a
            href="https://github.com"
            target="_blank"
            rel="noreferrer"
            className="hover:text-accent"
            aria-label="GitHub"
          >
            <Github className="h-4 w-4" />
          </a>
        </div>
      </div>
    </footer>
  );
}
