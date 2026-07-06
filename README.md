# ResumeTailor AI

> AI-powered resume tailoring that **preserves your design** and **boosts ATS compatibility** — without ever rewriting your layout or breaking hyperlinks.

ResumeTailor AI is a production-ready, full-stack web application that takes a
resume (PDF / DOCX) and a job description (PDF / TXT), and uses an LLM to
intelligently rewrite the *wording* of the resume to match the role. The
original formatting — fonts, margins, tables, columns, colors, bullet styles,
section order, **and every hyperlink** — is preserved exactly. The result is a
proper, selectable-text PDF (and DOCX) plus a detailed ATS compatibility report.

---

## ✨ Key Features

| Feature | Notes |
| --- | --- |
| **Document fidelity** | The document engine only replaces text content. Styles, runs, tables, headers/footers, images, bullets and numbering are untouched. |
| **Hyperlink preservation** | LinkedIn, GitHub, portfolio, email and other links stay clickable in both the preview and the downloaded PDF. |
| **Proper PDF export** | Selectable text, embedded fonts, real pagination, no flattening, no missing bullets/icons. |
| **Section order preserved** | Bullets are rewritten line-by-line in document order; sections are never reordered. |
| **No hallucination** | The AI rewrites *existing* content only. It never invents companies, dates, skills or achievements. |
| **ATS optimization** | Natural keyword injection, stronger action verbs, clearer impact — without robotic keyword stuffing. |
| **ATS report** | Score, keyword match %, missing keywords, strengths/weaknesses, suggestions, section strength and a keyword heatmap. |
| **Multi-provider AI** | OpenAI, Anthropic Claude, Google Gemini, local Ollama, or a deterministic Mock — switch via environment variables. |
| **Privacy first** | Uploaded files are processed in memory and deleted immediately after the job completes. |
| **Modern UI** | React + TypeScript + Tailwind + Framer Motion, Dodger-Blue accent, glassmorphism, fully responsive. |

---

## 🧱 Architecture

```
resume-tailor-ai/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/             # HTTP routes (upload, jobs, download, settings)
│   │   ├── ai/              # Modular provider architecture (OpenAI/Claude/Gemini/Ollama/Mock)
│   │   ├── ats/            # ATS scoring + report PDF generation
│   │   ├── document_engine/# DOCX + PDF engines (fidelity-critical)
│   │   ├── parsers/        # JD + DOCX/PDF metadata extraction
│   │   ├── services/       # file manager, in-memory job store, pipeline orchestrator
│   │   ├── utils/          # text, convert (LibreOffice), security helpers
│   │   ├── config.py       # pydantic-settings configuration
│   │   ├── schemas.py      # API request/response models
│   │   ├── logging_config.py
│   │   └── main.py         # FastAPI entrypoint
│   ├── requirements.txt
│   └── .env.example
├── frontend/                # React + TypeScript + Vite
│   ├── src/
│   │   ├── components/     # UI primitives + feature components
│   │   ├── hooks/          # useJob, useSettings
│   │   ├── lib/            # api client, types, utils
│   │   └── pages/          # Landing, Upload, Processing, Preview, ATSReport, Settings
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

**Processing pipeline (stages):**
1. **Parse resume** — extract rewritable text lines, formatting metadata, hyperlinks.
2. **Parse JD** — required/preferred/soft/technical skills, action verbs, ATS keywords, responsibilities, qualifications.
3. **Company research** *(optional)* — when enabled and an API is available.
4. **ATS analysis** — keyword set and recruiter expectations.
5. **Resume optimization** — line-by-line AI rewrite (1:1 mapping with the source).
6. **Keyword injection** — natural placement of role keywords.
7. **ATS score** — dashboard data + downloadable report PDF.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- *(Optional)* LibreOffice headless — only needed to render DOCX previews to PDF. The app works without it (it falls back to a text preview).

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # then edit AI_PROVIDER / keys
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000` and interactive docs at
`http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env              # defaults work via the Vite proxy
npm run dev
```

Open `http://localhost:5173`. The Vite dev server proxies `/api` to the
backend on port `8000`.

---

## 🤖 Configuring the AI Provider

Set `AI_PROVIDER` in `backend/.env` (or via the in-app **Settings** page, which
writes the `.env` for you):

| Provider | `AI_PROVIDER` | Required env |
| --- | --- | --- |
| OpenAI | `openai` | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| Anthropic Claude | `claude` | `ANTHROPIC_API_KEY`, `CLAUDE_MODEL` |
| Google Gemini | `gemini` | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| Ollama (local) | `ollama` | `OLLAMA_BASE_URL`, `OLLAMA_MODEL` |
| **Mock (default)** | `mock` | none — runs the full pipeline offline for testing fidelity |

> The **Mock** provider keeps the whole pipeline runnable without any API key:
> documents are preserved exactly and the ATS report is produced with
> deterministic local heuristics.

---

## 🛡️ How Fidelity Is Preserved

### DOCX (native, perfect fidelity)
Uses `python-docx` and operates at the **run/paragraph** level. It traverses
body paragraphs, table cells, and headers/footers, collects each rewritable
line, sends them to the AI as an ordered list, and writes the rewritten text
back into the *longest rewritable run* of each paragraph — keeping that run's
`rPr` (font, size, color, bold/italic). Hyperlink runs and field runs (page
numbers, TOC) are detected and **never touched**, so links remain fully
embedded and clickable.

### PDF (layout-preserving)
Uses PyMuPDF. It extracts each text line together with its font, size, color
and position, skips lines that intersect link annotations or are short
ALL-CAPS labels, and — for each rewritten line — removes the original text via
a redaction (background left intact) and re-inserts the new text using the
**exact embedded font** (extracted from the document and registered with
`insert_font`). Selectable text, vector art, images, tables and pagination are
all preserved.

---

## 🔌 API Reference

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Health + active provider |
| GET | `/api/settings` | Current provider configuration |
| PUT | `/api/settings` | Persist safe settings to `.env` |
| POST | `/api/process` | Upload `resume` (+ optional `jd`) → returns `job_id` |
| GET | `/api/jobs/{id}` | Poll job status, preview, ATS report, download URLs |
| GET | `/api/preview/{id}/{side}/{page}` | Original / tailored page image (PNG) |
| GET | `/api/download/{id}/{kind}` | Download `pdf`, `docx`, or `ats` report |

---

## 🔒 Security & Privacy

- Uploaded files are read **in memory** and never written to persistent storage.
- Temporary artifacts are deleted as soon as a job finishes.
- All uploads are validated by extension, size (≤ `MAX_FILE_MB`) and, for PDFs,
  by encryption/corruption checks.
- `PUT /api/settings` only writes a whitelisted subset of keys to `.env`.

---

## ⚠️ Known Limitations

- **PDFs that are scanned images** contain no extractable text, so they cannot
  be rewritten (the file is returned unchanged with a warning).
- **Text boxes** in DOCX are preserved visually but are not rewritten (their
  content is left intact — never broken).
- DOCX → PDF export requires LibreOffice; without it, DOCX previews fall back
  to the text diff view (the DOCX deliverable is still produced).

---

## 📄 License

MIT — free to use, modify, and showcase.
