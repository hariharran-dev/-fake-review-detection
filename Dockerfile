FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOST=0.0.0.0 PORT=8080 HISTORY_ENABLED=0 OPENBLAS_NUM_THREADS=1
COPY requirements-runtime.txt .
RUN pip install --no-cache-dir -r requirements-runtime.txt && useradd --create-home reviewer
COPY app.py api.py serve.py ./
COPY src/ src/
COPY templates/ templates/
COPY static/ static/
COPY models/fake_review_model.joblib models/
COPY reports/comparison.json reports/
USER reviewer
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['PORT']+'/health',timeout=3)"
CMD ["python", "serve.py"]
