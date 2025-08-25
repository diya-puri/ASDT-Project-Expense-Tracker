from models import db, User
from werkzeug.security import check_password_hash

def register(client, name="Test User", email="test@example.com", password="secret123"):
    return client.post("/register", data={
        "name": name,
        "email": email,
        "password": password,
        "confirm": password
    }, follow_redirects=True)

def login(client, email="test@example.com", password="secret123"):
    return client.post("/login", data={
        "email": email,
        "password": password
    }, follow_redirects=True)

def test_register_and_login(client):
    rv = register(client)
    assert b"Account created" in rv.data
    rv = login(client)
    assert b"Welcome back!" in rv.data
