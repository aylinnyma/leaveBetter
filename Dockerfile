FROM python:3.12-slim

# cache-bust: 2026-12-07
# Install Node.js 20
RUN apt-get update && apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY . .

RUN bash build.sh

EXPOSE 8000

CMD ["bash", "-c", "cd src/backend && python manage.py migrate --settings=leavebetter.settings_production && gunicorn leavebetter.wsgi --bind 0.0.0.0:${PORT:-8000} --workers 2"]
