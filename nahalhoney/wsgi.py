"""
WSGI config for nahalhoney project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nahalhoney.settings')

application = get_wsgi_application()
app = application  # name Vercel looks for


def _prepare_online_database():
    """On Vercel there is no shell, so create/update the tables when a server starts.

    `migrate` does nothing when the tables are already up to date. If the environment
    variables DASHBOARD_ADMIN_USERNAME and DASHBOARD_ADMIN_PASSWORD are set (in Vercel →
    Settings → Environment Variables), a dashboard login with those details is created once.
    """
    from django.core.management import call_command

    try:
        call_command('migrate', interactive=False, verbosity=0)
    except Exception as exc:  # another server may be migrating at the same moment
        print(f'migrate skipped: {exc}')

    username = os.environ.get('DASHBOARD_ADMIN_USERNAME')
    password = os.environ.get('DASHBOARD_ADMIN_PASSWORD')
    if username and password:
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            if not User.objects.filter(username=username).exists():
                User.objects.create_superuser(username=username, email='', password=password)
        except Exception as exc:
            print(f'admin login not created: {exc}')


from django.conf import settings  # noqa: E402

if settings.ON_VERCEL:
    _prepare_online_database()
