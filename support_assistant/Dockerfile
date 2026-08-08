FROM python:3.11-slim
ENV PHYTHONDONTWRITEBYTECODE=1\
    PHYTHONUNBUFFERED=1\
    MOCK_LLM=1

WORKDIR /app

RUN apt-get update &&  apt-get install -y --no-install-recommends\
    build-essential \
    && rm -rf /var/lib/apt-get/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 7860


CMD ["uvicorn", "app:app","--host","0.0.0.0","--port","7860"]
