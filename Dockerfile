FROM python:3.14-slim
WORKDIR /app
COPY app.py smart_tour.py ./
COPY data/ data/
ENV SMART_HOST=0.0.0.0
CMD ["python", "app.py"]