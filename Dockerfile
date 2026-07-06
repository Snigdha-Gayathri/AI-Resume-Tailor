# ==========================================
# Stage 1: Build the React/Vite Frontend
# ==========================================
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# ==========================================
# Stage 2: Runtime Environment (FastAPI + UI)
# ==========================================
FROM python:3.11-slim

# Install system dependencies required for PDF processing (PyMuPDF, Pillow)
# and optional LibreOffice for DOCX -> PDF preview rendering.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libreoffice-writer \
    libreoffice-java-common \
    default-jre-headless \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python backend dependencies
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend source code
COPY backend/ ./backend/

# Copy compiled static frontend build from Stage 1
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

# Set environment variables for production
ENV PYTHONUNBUFFERED=1
ENV AI_PROVIDER=mock
ENV HOST=0.0.0.0
ENV PORT=8000
ENV TEMP_DIR=/tmp/resume_tailor
ENV LIBREOFFICE_BIN=libreoffice

EXPOSE 8000

# Start Uvicorn web server bound to Render's PORT environment variable
WORKDIR /app/backend
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
