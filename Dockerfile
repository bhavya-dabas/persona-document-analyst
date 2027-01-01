FROM python:3.14-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends git tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md ./
COPY persona_analyst ./persona_analyst
RUN pip install --no-cache-dir .

USER nobody
ENTRYPOINT ["persona-analyst"]
