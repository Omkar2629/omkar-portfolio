"""Pipe stdout directly to an environment variable or clipboard."""
import base64
import os
from getpass import getpass

import django

if __name__ == "__main__":
    os.environ["BUILD_STATIC"] = "yes"
    os.environ["DJANGO_SETTINGS_MODULE"] = "portfolio.settings"
    django.setup()
    from django.contrib.auth.hashers import make_password

    password = getpass("New Studio password (16+ characters): ")
    if len(password) < 16 or password != getpass("Confirm password: "):
        raise SystemExit("Password too short or mismatched.")
    print(base64.b64encode(make_password(password).encode()).decode())
