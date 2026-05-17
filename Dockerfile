FROM python:3.12-slim

# opencv runtime deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY src/ ./src/
COPY models/ ./models/
COPY referat/recunoastere-faciala-cu-pca-si-svm.pdf ./referat/recunoastere-faciala-cu-pca-si-svm.pdf
COPY web/ ./web/
# /slides and /slides-dev both serve self-contained revealjs HTML bundles
# from web/static/generated/ (built locally with manim-slides convert
# --one-file). No slides/ folder on the container.

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:5000/',timeout=3).status==200 else 1)" || exit 1

CMD ["gunicorn", "--workers", "2", "--bind", "0.0.0.0:5000", "--timeout", "120", "web.app:app"]
