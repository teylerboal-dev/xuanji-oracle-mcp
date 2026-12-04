FROM python:3.12-slim

WORKDIR /app
COPY xuanji_mcp.py pyproject.toml README.md LICENSE ./
RUN pip install --no-cache-dir .

ENTRYPOINT ["xuanji-oracle-mcp"]
