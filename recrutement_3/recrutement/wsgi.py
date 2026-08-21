"""
11;rgb:3030/0a0a/2424WSGI config for recrutement project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'recrutement.settings')

application = get_wsgi_application()
# Ajoutez cette ligne pour Vercel :
app = application
