#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python src/manage.py collectstatic --no-input
python src/manage.py migrate --no-input

if [ "${SEED_ON_BUILD:-false}" = "true" ]; then
  python src/manage.py seed_data
fi
