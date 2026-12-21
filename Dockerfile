FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ backend/
COPY database/ database/
COPY migrations/ migrations/
COPY ml/ ml/
COPY data/ data/
COPY frontend/index.html frontend/index.html
COPY smart_tour.py ./
COPY docs/quality/golden-dataset/ docs/quality/golden-dataset/
COPY tests/ tests/
ENV SMART_HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
CMD ["python", "-m", "backend.routers.ai"]
