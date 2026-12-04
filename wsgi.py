"""WSGI entry point untuk deployment PythonAnywhere.

Jalankan lokal (opsional):
    python run.py
"""

from web import create_app

app = create_app()
