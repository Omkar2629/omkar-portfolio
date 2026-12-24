from pathlib import Path
import os, secrets
BASE_DIR=Path(__file__).resolve().parent.parent
DEBUG=False
building=os.environ.get('BUILD_STATIC')=='yes'
if not building and not os.environ.get('RAILWAY_VOLUME_MOUNT_PATH'):
    raise RuntimeError('Attach a persistent volume at /data first.')
DATA=Path(os.environ.get('RAILWAY_VOLUME_MOUNT_PATH','/data')) if not building else BASE_DIR
if building:
    SECRET_KEY=secrets.token_urlsafe(64)
else:
    key=DATA/'signing-key'
    if not key.exists():
        with key.open('x') as out: out.write(secrets.token_urlsafe(64))
        key.chmod(0o600)
    SECRET_KEY=key.read_text().strip()
    if len(SECRET_KEY)<60: raise RuntimeError('Invalid signing key')
DOMAIN=os.environ.get('RAILWAY_PUBLIC_DOMAIN','')
ALLOWED_HOSTS=[DOMAIN] if DOMAIN else []
SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=86400
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=False
SESSION_COOKIE_AGE=43200
SECURE_REFERRER_POLICY='same-origin'
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':DATA/'live.sqlite3','OPTIONS':{'timeout':15}}}
MEDIA_ROOT=DATA/'media'
MEDIA_URL='/media/'
STATIC_URL='/static/'
STATIC_ROOT=BASE_DIR/'staticfiles'
STATICFILES_DIRS=[BASE_DIR/'static']
STORAGES={'default':{'BACKEND':'django.core.files.storage.FileSystemStorage'},'staticfiles':{'BACKEND':'whitenoise.storage.CompressedManifestStaticFilesStorage'}}
ROOT_URLCONF='portfolio.urls'
LOGIN_URL='/login/'
LOGIN_REDIRECT_URL='/dashboard/'
LANGUAGE_CODE='en-us'
TIME_ZONE='Asia/Kolkata'
USE_TZ=True
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
EMAIL_BACKEND='django.core.mail.backends.dummy.EmailBackend'
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.'+v} for v in ('UserAttributeSimilarityValidator','MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator')]
INSTALLED_APPS=['django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','main']
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware','portfolio.guard.Guard','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
