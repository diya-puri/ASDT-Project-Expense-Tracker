# Expense Tracker (Flask + SQLite)

A clean, student-friendly **Expense Tracker** that demonstrates **Advanced Software Development Techniques**:
- Flask MVC structure
- SQLite database (SQLAlchemy ORM)
- Authentication (register/login/logout) with Flask-Login
- CRUD for **Categories** and **Expenses**
- **Dashboard** with monthly summary and a category-wise chart (Chart.js)
- **Filtering** by month/year/category/search
- **CSV export**
- **Unit tests** with pytest
- Git-ready (`.gitignore` provided)

## 1) Project Structure

```
expense-tracker/
├─ app.py
├─ config.py
├─ models.py
├─ forms.py
├─ requirements.txt
├─ README.md
├─ .gitignore
├─ static/
│  └─ style.css
├─ templates/
│  ├─ base.html
│  ├─ dashboard.html
│  ├─ auth/
│  │  ├─ login.html
│  │  └─ register.html
│  ├─ expenses/
│  │  ├─ list.html
│  │  └─ create_edit.html
│  └─ categories/
│     ├─ list.html
│     └─ create_edit.html
└─ tests/
   ├─ conftest.py
   ├─ test_auth.py
   └─ test_expense.py
```

## 2) Setup (Windows/Mac/Linux)

```bash
# 1) Create & activate virtual env
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
# source .venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Run the app
python app.py
# or
# flask --app app run
```

Open: http://127.0.0.1:5000

Default DB is **SQLite** file `expense_tracker.db` created in the project root.

> Optional: set a custom secret key / database via environment variables:
```
set SECRET_KEY=your-secret
set DATABASE_URL=sqlite:///expense_tracker.db
```

## 3) Running Tests

```bash
pytest -q
```

## 4) Sample Login
Register a new account at `/register`, then login at `/login`.

## 5) Features to Try
- Add a **Category** (e.g., Food, Travel, Shopping)
- Add **Expenses** with amount, date, description
- Filter expenses by **month/year/category**
- View **Dashboard** for monthly totals + category chart
- Export expenses as **CSV**

## 6) Future Scope
- Recurring expenses, budgets, mobile-friendly PWA, file receipts upload, multi-currency.
