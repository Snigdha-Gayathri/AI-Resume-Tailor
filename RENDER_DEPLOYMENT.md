# 🚀 Deploying ResumeTailor AI on Render

This guide provides step-by-step instructions for deploying **ResumeTailor AI** on [Render](https://render.com). The application has been fully optimized for production, supporting both **All-in-One Full-Stack Docker deployment** (recommended for Render's Free Tier) and **Separate Frontend + Backend services**.

---

## ❓ Does it need an API Key?

> [!IMPORTANT]
> **No, an API key is NOT strictly required to run or deploy the app!**

By default, the application runs with `AI_PROVIDER=mock`. In Mock mode:
* The entire resume parsing, line extraction, fidelity preservation, and ATS scoring pipeline runs offline without any API calls.
* Documents are preserved with 100% layout fidelity, and deterministic local heuristics generate the ATS report.

### Enabling Real AI Providers (Optional)
If you wish to use live LLM rewrites, set the appropriate environment variables in your Render Dashboard or via the web application's **Settings** tab:
| Provider | `AI_PROVIDER` | Required Environment Variables |
| :--- | :--- | :--- |
| **OpenAI** | `openai` | `OPENAI_API_KEY`, `OPENAI_MODEL` (default: `gpt-4o-mini`) |
| **Anthropic Claude** | `claude` | `ANTHROPIC_API_KEY`, `CLAUDE_MODEL` (default: `claude-3-5-sonnet-20241022`) |
| **Google Gemini** | `gemini` | `GEMINI_API_KEY`, `GEMINI_MODEL` (default: `gemini-1.5-flash`) |
| **Ollama (Local)** | `ollama` | `OLLAMA_BASE_URL`, `OLLAMA_MODEL` (default: `llama3.1`) |

---

## 🛠️ Method 1: Blueprint Deployment (One-Click / Recommended)

We have included a `render.yaml` Blueprint file in the repository that automatically sets up an **All-in-One Docker Web Service** on Render's Free Tier.

1. Push this project repository to your GitHub or GitLab account.
2. Log in to your [Render Dashboard](https://dashboard.render.com/).
3. Click the **New +** button and select **Blueprint**.
4. Connect your repository.
5. Render will automatically detect the `render.yaml` configuration and create the `resume-tailor-ai` web service.
6. Click **Apply**.
7. Once deployed, open your service URL (e.g., `https://resume-tailor-ai.onrender.com`). Both the React UI and FastAPI API will be served seamlessly from this single URL!

---

## 🐳 Method 2: Manual Docker Web Service Setup

If you prefer setting up the web service manually without Blueprints:

1. In the Render Dashboard, click **New +** -> **Web Service**.
2. Connect your repository.
3. In the setup form, set:
   * **Runtime**: `Docker`
   * **Plan**: `Free` (or any paid plan)
   * **Health Check Path**: `/healthz`
4. Under **Environment Variables**, add:
   * `AI_PROVIDER`: `mock` (or `openai`, `claude`, `gemini`)
   * `OPENAI_API_KEY` (or your chosen provider's key, if not using mock)
   * `CORS_ORIGINS`: `*`
   * `LOG_LEVEL`: `INFO`
5. Click **Create Web Service**.

---

## ⚙️ Method 3: Separate Services (Static CDN + Python API)

If you prefer separating the frontend and backend onto two distinct services:

### Step 1: Deploy Backend Web Service
1. Create a new **Web Service** on Render connected to your repo.
2. Set **Root Directory** to `backend`.
3. Set **Runtime** to `Python 3`.
4. Set **Build Command** to:
   ```bash
   pip install -r requirements.txt
   ```
5. Set **Start Command** to:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
6. Under **Environment Variables**, set:
   * `CORS_ORIGINS`: `*` (or your frontend's Render URL once known)
   * `AI_PROVIDER`: `mock` (or your provider key)

### Step 2: Deploy Frontend Static Site
1. Create a new **Static Site** on Render connected to your repo.
2. Set **Root Directory** to `frontend`.
3. Set **Build Command** to:
   ```bash
   npm install && npm run build
   ```
4. Set **Publish Directory** to `dist` (or `./dist`).
5. Under **Environment Variables**, set:
   * `VITE_API_URL`: `https://<your-backend-service-name>.onrender.com/api`

---

## 🔧 Architectural Details & Cloud Optimizations

* **Zero-CORS Full-Stack SPA Routing**: When built with Docker, the Vite frontend is compiled in Stage 1 and copied into the Python runtime image in Stage 2. FastAPI automatically detects `frontend/dist` and mounts `index.html` as a catch-all SPA handler for non-API routes.
* **LibreOffice Preview Fallback**: The Docker image includes headless LibreOffice Writer (`libreoffice-writer`) and a Java headless JRE so that uploaded DOCX files can be rendered cleanly into PDF preview images during job processing.
* **Ephemeral Storage Compatibility**: All resume and job description uploads are processed entirely in memory. Temporary job outputs are written to `/tmp/resume_tailor` and cleaned up immediately after delivery.
* **Dynamic Settings Invalidation**: Modifying AI provider settings from the web UI (`PUT /api/settings`) updates `os.environ` and clears Pydantic's `get_settings()` LRU cache on the fly, ensuring changes take effect immediately without requiring a server restart.
