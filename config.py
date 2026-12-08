"""Application configuration classes (selected by the application factory)."""
import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.environ.get("USQMS_SECRET_KEY", "dev-only-change-me")
    # None -> the factory builds a SQLite file inside the instance/ folder.
    SQLALCHEMY_DATABASE_URI = os.environ.get("USQMS_DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)   # NFR-04: 30-minute idle timeout
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    CSRF_ENABLED = True
    REFRESH_SECONDS = 5                                 # NFR-02: screens refresh every 5 s


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test"
    SQLALCHEMY_DATABASE_URI = "sqlite://"   # in-memory database for each test
    CSRF_ENABLED = False
