"""Entry point serverless Vercel.

Semua request diarahkan ke sini melalui vercel.json.
"""

import sys
from pathlib import Path

# Pastikan root proyek ada di sys.path agar `import web` dan `import src` jalan.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from web import create_app  # noqa: E402

app = create_app()
