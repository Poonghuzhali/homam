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

from django.contrib.auth import get_user_model
su_user = os.getenv('DJANGO_SUPERUSER_USERNAME', '').strip()
su_email = os.getenv('DJANGO_SUPERUSER_EMAIL', '').strip()
su_pass = os.getenv('DJANGO_SUPERUSER_PASSWORD', '').strip()
if su_user and su_pass:
    User = get_user_model()
    u, created = User.objects.get_or_create(
        username=su_user,
        defaults={'email': su_email, 'is_staff': True, 'is_superuser': True},
    )
    if created:
        u.set_password(su_pass)
        u.save()
        print(f'Created superuser: {su_user}')
    elif os.getenv('DJANGO_SUPERUSER_RESET', '').lower() in ('1', 'true', 'yes'):
        u.is_staff = True
        u.is_superuser = True
        if su_email:
            u.email = su_email
        u.set_password(su_pass)
        u.save()
        print(f'Reset superuser password: {su_user}')
    else:
        print(f'Superuser {su_user} already exists; skipping.')
"
