import base64
import os, json, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE','portfolio.settings')
os.umask(0o077)
django.setup()
from django.core.management import call_command
from django.contrib.auth import get_user_model
from django.db import transaction
from django.apps import apps
from django.contrib.auth.hashers import identify_hasher
call_command('migrate',interactive=False,verbosity=0)
User=get_user_model()
if not User.objects.exists():
    if any(apps.get_model("main", name).objects.exists() for name in
           ("project", "education", "profile", "certification", "internship", "contactmessage")):
        raise RuntimeError("Existing data found. Restore the owner before starting.")
    encoded=base64.b64decode(os.environ['INITIAL_OWNER_HASH']).decode()
    identify_hasher(encoded)
    with transaction.atomic():
        with open('content.json', encoding='utf-8') as source:
            seed = json.load(source)
        for name in ('project', 'education', 'internship', 'certification'):
            rows = seed[name]
            model=apps.get_model('main',name)
            for row in rows:
                model(**row).save_base(raw=True,force_insert=True)
        User.objects.create(username=os.environ['INITIAL_OWNER_NAME'],password=encoded,is_staff=True,is_superuser=True)
os.environ.pop('INITIAL_OWNER_HASH',None)
if __name__=='__main__':
    import sys
    os.execv(sys.executable,[sys.executable,'-m','gunicorn','--bind','0.0.0.0:8080','--workers','1','--threads','3','portfolio.wsgi:application'])
