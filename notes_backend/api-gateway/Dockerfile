FROM python:3.12-slim

WORKDIR /app

COPY api-gateway/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY api-gateway/ ./api-gateway/

ENV PYTHONPATH=/app
EXPOSE 5000

CMD ["python", "api-gateway/app.py"]
