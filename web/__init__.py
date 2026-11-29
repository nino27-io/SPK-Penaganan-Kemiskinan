import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from config import Config


db = SQLAlchemy()


def create_app():
    # Vercel: filesystem read-only kecuali /tmp.
    # Arahkan instance_path (SQLite + upload) ke /tmp saat berjalan di Vercel.
    instance_path = None

    if os.environ.get("VERCEL"):
        instance_path = "/tmp/instance"

    if instance_path and not os.path.isabs(instance_path):
        instance_path = os.path.abspath(instance_path)

    app = Flask(__name__, instance_path=instance_path)
    app.config.from_object(Config)

    # Pastikan folder instance (SQLite + upload) selalu ada.
    # Di PythonAnywhere folder ini tidak ikut ter-clone karena di-.gitignore.
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(os.path.join(app.instance_path, "uploads"), exist_ok=True)

    db.init_app(app)

    from web.routes import main
    app.register_blueprint(main)

    with app.app_context():
        db.create_all()

    return app