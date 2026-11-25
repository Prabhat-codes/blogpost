"""WSGI entry point."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "blogpost.settings")

application = get_wsgi_application()

from django.conf import settings  # noqa: E402

if settings.ON_VERCEL:
    # The demo database lives in /tmp, so build it each time a new server starts.
    from django.core.management import call_command

    call_command("migrate", verbosity=0)
    call_command("seed_demo", verbosity=0)
