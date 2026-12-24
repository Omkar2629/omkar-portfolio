# Omkar Subhankar · Developer portfolio

[Explore the live portfolio](https://omkar.up.railway.app) · [GitHub profile](https://github.com/Omkar2629)

A Django portfolio for work in robotics operations, data engineering and backend development. Visitors can explore project case studies, browse experience and certifications, download a résumé and send a message. Portfolio Studio lets the owner publish updates without a code release.

[![Desktop homepage](docs/desktop.jpg)](https://omkar.up.railway.app)

<details>
<summary>Mobile homepage</summary>

<img src="docs/mobile.jpg" alt="Portfolio on a phone" width="320">
</details>

## Architecture

| Layer | Implementation |
| --- | --- |
| Public site | Django 5.2 views in `main/public.py`, server-rendered templates, CSS and vanilla JavaScript |
| Portfolio Studio | `main/studio.py` handles owner authentication, forms, publishing and the contact inbox |
| Storage | Django ORM and SQLite on a persistent volume. Pillow converts image uploads to JPEG |
| Serving | Gunicorn runs Django behind Railway HTTPS. WhiteNoise serves compressed static assets. Django checks publication status before serving media |
| Bootstrap | `start.py` applies migrations, imports public seed records on first use and creates the owner. Migration 0013 supplies the skill groups |

## Run locally

Use Python 3.12 and a POSIX shell. The following creates a new local data directory and prompts for a Studio password. Keep the directory private.

```sh
git clone https://github.com/Omkar2629/omkar-portfolio.git
cd omkar-portfolio
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data
export RAILWAY_VOLUME_MOUNT_PATH="$PWD/data"
export DJANGO_SETTINGS_MODULE=portfolio.local
export INITIAL_OWNER_NAME=localowner
INITIAL_OWNER_HASH=$(python owner_hash.py) && export INITIAL_OWNER_HASH
python manage.py collectstatic --noinput
python -c 'import start'
unset INITIAL_OWNER_HASH INITIAL_OWNER_NAME
python manage.py check
python manage.py test
python manage.py runserver 127.0.0.1:8000
```

Open [the homepage](http://127.0.0.1:8000/) or [Studio login](http://127.0.0.1:8000/login/). In a new shell, reactivate the environment and restore the volume path and local settings before running the server. Repeat static collection after asset edits.

## Portfolio Studio

Sign in with an active staff superuser account at `/login/`. From `/dashboard/`, edit profile details, upload a portrait or résumé, maintain skills and experience, reorder projects and preview drafts. Publish a project to expose its detail page and cover. Contact submissions stay in the database and can be marked read in Studio.

The repository includes the public fallback portrait, résumé and illustrations. No uploads are required. Treat real inbox messages, unpublished drafts, database backups and signing keys as private.

## Railway deployment

For a separate installation, use the root Dockerfile with a single service instance. Review resource costs before provisioning. Keep production on the default `portfolio.settings` module.

1. Mount a [persistent volume](https://docs.railway.com/volumes) at `/data`. Keep the database, signing key and media together when backing up or restoring.
2. Generate a public domain targeting port 8080. Check the [Railway variables](https://docs.railway.com/reference/variables) below.
3. Set both initial owner variables privately before first startup. On macOS, run `python owner_hash.py | pbcopy` in the local virtual environment and paste the result into the service secret field. Protect the encoded hash like a password.
4. Deploy manually. The image collects static files at build time. At runtime, verify the homepage, project details and Studio login. Remove the initial owner variables once the owner exists on persistent storage.

| Variable | Purpose |
| --- | --- |
| `RAILWAY_VOLUME_MOUNT_PATH` | Writable runtime directory supplied by the mounted volume |
| `RAILWAY_PUBLIC_DOMAIN` | Allowed production hostname without scheme or path |
| `INITIAL_OWNER_NAME` | Username for first initialization only |
| `INITIAL_OWNER_HASH` | Base64-encoded Django password hash for first initialization only |
| `BUILD_STATIC` | Set to `yes` by the Docker build only |

Production enforces HTTPS and secure cookies. Keep local settings confined to loopback. Never use the live volume for development or tests.

## Author

**Omkar Subhankar** · [@Omkar2629](https://github.com/Omkar2629)
