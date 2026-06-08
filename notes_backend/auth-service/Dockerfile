FROM python:3.12-slim

WORKDIR /app

# Copy shared utilities first (shared layer)
COPY shared/ ./shared/

# Copy service code and deps
COPY auth-service/requirements.txt ./auth-service/requirements.txt
RUN pip install --no-cache-dir -r auth-service/requirements.txt

COPY auth-service/ ./auth-service/

ENV PYTHONPATH=/app
EXPOSE 5001

CMD ["python", "auth-service/app.py"]
