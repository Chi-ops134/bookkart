"""Vercel runs the site from here.

Vercel only lets the site write to /tmp, and that is wiped from time to time,
so the database is rebuilt there with the sample books when it is missing.
Accounts and orders made on the Vercel copy do not last.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookexchange.settings')
os.environ.setdefault('BOOKKART_DB', '/tmp/bookkart.sqlite3')

import django  # noqa: E402

django.setup()

from django.core.management import call_command  # noqa: E402

call_command('migrate', verbosity=0, interactive=False)
call_command('add_sample_books', verbosity=0)

from django.core.wsgi import get_wsgi_application  # noqa: E402

app = get_wsgi_application()
