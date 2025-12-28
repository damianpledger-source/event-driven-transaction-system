FROM python:3.11
WORKDIR /app
RUN pip install redis psycopg2-binary
COPY . .
CMD ["python", "worker.py"]
