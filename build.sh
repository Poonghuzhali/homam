#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python src/manage.py collectstatic --no-input
python src/manage.py migrate --no-input

python -c "
import os, shutil, sys, django
sys.path.insert(0, 'src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.core.management import call_command
from apps.catalog.models import Service
from apps.content.models import SiteSetting

seed_root = 'src/seed_media'
media_root = 'src/media'
if os.path.isdir(seed_root):
    copied = 0
    for dirpath, _, filenames in os.walk(seed_root):
        rel_dir = os.path.relpath(dirpath, seed_root)
        target_dir = media_root if rel_dir == '.' else os.path.join(media_root, rel_dir)
        os.makedirs(target_dir, exist_ok=True)
        for fname in filenames:
            src_file = os.path.join(dirpath, fname)
            dst_file = os.path.join(target_dir, fname)
            if not os.path.exists(dst_file):
                shutil.copy2(src_file, dst_file)
                copied += 1
    print(f'Seed media ready ({copied} files copied).')

if Service.objects.count() == 0 or SiteSetting.objects.count() == 0:
    print('Loading initial CMS data into empty database...')
    call_command('loaddata', 'src/initial_data.json')
    print(f'Loaded OK: {Service.objects.count()} services.')
else:
    print(f'Database already seeded ({Service.objects.count()} services); skipping loaddata.')
"
