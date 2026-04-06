"""
request_tracker/settings/dev.py
Development overrides — never use in production.
"""
from .base import *  # noqa: F401, F403
import os

DEBUG = True
ALLOWED_HOSTS = ["*"]

# SECRET_KEY for dev — never use in production!
SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-dev-default")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
    }
}

# Show emails in the console during development
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Django Debug Toolbar (optional — install django-debug-toolbar if desired)
# INSTALLED_APPS += ["debug_toolbar"]
# MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
# INTERNAL_IPS = ["127.0.0.1"]