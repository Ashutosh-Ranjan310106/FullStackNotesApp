FROM python:3.12-slim

WORKDIR /app

COPY shared/ ./shared/

COPY notes-service/requirements.txt ./notes-service/requirements.txt
RUN pip install --no-cache-dir -r notes-service/requirements.txt

COPY notes-service/ ./notes-service/

ENV PYTHONPATH=/app
EXPOSE 5002

CMD ["python", "notes-service/app.py"]
