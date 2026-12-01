FROM node:24.22.0-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --include=optional --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12.15-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PORT=8080
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 10001 --create-home racecraft
COPY backend/ ./backend/
COPY data/ ./data/
COPY frontend/public/favicon.svg ./frontend/public/favicon.svg
COPY --from=frontend /build/dist ./frontend/dist
USER racecraft
EXPOSE 8080
CMD ["sh","-c","exec uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1 --limit-concurrency 24 --timeout-keep-alive 5"]
