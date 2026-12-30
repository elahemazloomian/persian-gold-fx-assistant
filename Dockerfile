FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY prompts ./prompts
COPY schemas ./schemas
COPY data ./data
ENV PYTHONPATH=/app FASTEMBED_CACHE_PATH=/models PYTHONUNBUFFERED=1
CMD ["uvicorn", "src.api.main:app", "--host", "127.0.0.1", "--port", "8000"]
