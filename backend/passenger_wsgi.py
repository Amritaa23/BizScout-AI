"""Entry point for cPanel "Setup Python App" (Passenger speaks WSGI, FastAPI is ASGI).

Application startup file: passenger_wsgi.py   Application entry point: application
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from a2wsgi import ASGIMiddleware  # noqa: E402

from app.main import app  # noqa: E402
from app.seed import seed  # noqa: E402

# a2wsgi does not run FastAPI's startup event, so create tables / seed data here.
seed()

application = ASGIMiddleware(app)
