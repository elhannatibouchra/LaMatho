FROM node:24-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./frontend/
RUN npm ci --prefix frontend --no-audit --no-fund
COPY frontend/index.html frontend/vite.config.js ./frontend/
COPY frontend/src ./frontend/src
COPY frontend/public ./frontend/public
COPY content/geometry.json ./content/geometry.json
COPY lamatho_pack1/ ./lamatho_pack1/
COPY lamatho_pack2/ ./lamatho_pack2/
RUN npm run build --prefix frontend

FROM python:3.12-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 LAMATHO_ENV=cloud
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt \
    && addgroup --system lamatho && adduser --system --ingroup lamatho lamatho
COPY backend/app ./backend/app
COPY backend/migrations ./backend/migrations
COPY content ./content
COPY --from=frontend /build/frontend/dist ./frontend/dist
USER lamatho
CMD ["sh", "-c", "exec python -m uvicorn backend.app.main:app --host 0.0.0.0 --port \"${PORT:-8000}\" --no-access-log --limit-concurrency 48 --timeout-keep-alive 5"]
