from models import db, User, Category, Expense
from werkzeug.security import generate_password_hash

def auth_user(client, app):
    with app.app_context():
        u = User(name="A", email="a@a.com", password_hash=generate_password_hash("pass123"))
        db.session.add(u); db.session.commit()
    client.post("/login", data={"email":"a@a.com", "password":"pass123"}, follow_redirects=True)

def test_create_category_and_expense(client, app):
    auth_user(client, app)

    # Create category
    rv = client.post("/categories/create", data={"name":"Food"}, follow_redirects=True)
    assert b"Category created" in rv.data

    # Add expense
    rv = client.post("/expenses/create", data={
        "amount": "250.50",
        "date": "2025-08-01",
        "category": 1,
        "payment_method": "UPI",
        "description": "Lunch"
    }, follow_redirects=True)
    assert b"Expense added" in rv.data

    # List expenses & total
    rv = client.get("/expenses", follow_redirects=True)
    assert b"Lunch" in rv.data
    assert b"250.50" in rv.data
