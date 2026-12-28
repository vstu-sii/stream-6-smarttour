FROM python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0
WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
COPY backend/ backend/
COPY database/ database/
COPY migrations/ migrations/
COPY ml/ ml/
COPY data/ data/
COPY frontend/ frontend/
COPY smart_tour.py ./
COPY docs/quality/golden-dataset/ docs/quality/golden-dataset/
COPY tests/ tests/
ENV SMART_HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
CMD ["python", "-m", "backend.routers.ai"]
