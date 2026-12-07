#!/usr/bin/env bash
set -e

echo "=== Installing frontend dependencies ==="
cd src/frontend
npm install

echo "=== Building React frontend ==="
npm run build

echo "=== Copying React build to Django folder ==="
mkdir -p ../backend/react_build
cp -r build/. ../backend/react_build/

echo "=== Installing Python dependencies ==="
cd ../backend
python -m pip install -r requirements.txt

echo "=== Collecting static files ==="
# SECRET_KEY required by settings_production; use a dummy here since
# collectstatic does not touch the database or use the real key.
SECRET_KEY=build-time-placeholder \
  DATABASE_URL=sqlite:////tmp/build.db \
  python manage.py collectstatic --noinput --settings=leavebetter.settings_production

echo "=== Build complete ==="
