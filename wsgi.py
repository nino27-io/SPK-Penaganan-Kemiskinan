"""WSGI entry point untuk deployment (Gunicorn / Render).

Jalankan lokal:
    gunicorn --workers 1 --threads 4 --timeout 120 wsgi:app

Catatan: gunakan --workers 1 agar state workflow in-memory
(_WORKFLOWS di web/services/spk_service.py) tetap konsisten
di seluruh request.
"""

from web import create_app

app = create_app()
