import os
import tempfile
import pytest
from app import create_app
from models import db

@pytest.fixture()
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test"
    })
    with app.app_context():
        db.drop_all()
        db.create_all()
    yield app

@pytest.fixture()
def client(app):
    return app.test_client()
