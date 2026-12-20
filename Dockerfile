FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agentbench agentbench
COPY data data
COPY web web
RUN useradd -r appuser
USER appuser
EXPOSE 8000
CMD ["uvicorn","agentbench.server:app","--host","0.0.0.0","--port","8000"]
