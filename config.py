
import os


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "dev-key-spk-kemiskinan",
    )

    SQLALCHEMY_DATABASE_URI = "sqlite:///spk_kemiskinan.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
