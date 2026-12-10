FROM python:3.12-slim

WORKDIR /app
RUN pip install --no-cache-dir redis rq pillow
COPY tasks.py submit.py ./
CMD ["rq", "worker", "--url", "redis://redis:6379"]
