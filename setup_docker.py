import os

# Dockerfile
DOCKERFILE = """
FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y gcc libpq-dev && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["gunicorn", "mediqueue.wsgi:application", "--bind", "0.0.0.0:8000"]
"""

with open(r'D:\3.Build\Medical Project\Dockerfile', 'w') as f:
    f.write(DOCKERFILE.strip())

# docker-compose.yml
DOCKER_COMPOSE = """
version: '3.8'
services:
  web:
    build: .
    command: gunicorn mediqueue.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db
  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: mediqueue
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password

volumes:
  postgres_data:
"""

with open(r'D:\3.Build\Medical Project\docker-compose.yml', 'w') as f:
    f.write(DOCKER_COMPOSE.strip())
