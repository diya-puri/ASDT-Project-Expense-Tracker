from datetime import datetime, date
import csv
from io import StringIO
from flask import Flask, render_template, redirect, url_for, request, flash, send_file, make_response
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
from config import Config
from models import db, User, Category, Expense
from forms import RegisterForm, LoginForm, CategoryForm, ExpenseForm

basedir = os.path.abspath(os.path.dirname(__file__))

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Create tables
    with app.app_context():
        db.create_all()

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    # -------- AUTH --------
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = RegisterForm()
        if form.validate_on_submit():
            if User.query.filter_by(email=form.email.data.lower()).first():
                flash("Email already registered.", "warning")
                return redirect(url_for("register"))
            user = User(
                name=form.name.data.strip(),
                email=form.email.data.lower().strip(),
                password_hash=generate_password_hash(form.password.data),
            )
            db.session.add(user)
            db.session.commit()
            flash("Account created. Please login.", "success")
            return redirect(url_for("login"))
        return render_template("auth/register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.lower()).first()
            if user and check_password_hash(user.password_hash, form.password.data):
                login_user(user, remember=form.remember.data)
                flash("Welcome back!", "success")
                next_url = request.args.get("next") or url_for("dashboard")
                return redirect(next_url)
            flash("Invalid email or password.", "danger")
        return render_template("auth/login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("Logged out.", "info")
        return redirect(url_for("login"))

    # -------- DASHBOARD --------
    @app.route("/dashboard")
    @login_required
    def dashboard():
        # Filters
        today = date.today()
        month = int(request.args.get("month", today.month))
        year = int(request.args.get("year", today.year))

        # Get expenses for this month
        expenses = Expense.query.filter(
            Expense.user_id == current_user.id,
            db.extract("month", Expense.date) == month,
            db.extract("year", Expense.date) == year
        ).all()

        # Totals by category
        totals = {}
        total_amount = 0.0
        for e in expenses:
            cat_name = e.category.name if e.category else "Uncategorized"
            totals[cat_name] = totals.get(cat_name, 0.0) + float(e.amount)
            total_amount += float(e.amount)

        # Build chart data
        labels = list(totals.keys())
        values = [round(v, 2) for v in totals.values()]

        # Make category list for filters
        categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name.asc()).all()

        return render_template("dashboard.html", month=month, year=year, total_amount=round(total_amount, 2),
                               labels=labels, values=values, categories=categories)

    # -------- CATEGORY CRUD --------
    @app.route("/categories")
    @login_required
    def categories():
        cats = Category.query.filter_by(user_id=current_user.id).order_by(Category.name.asc()).all()
        return render_template("categories/list.html", categories=cats)

    @app.route("/categories/create", methods=["GET", "POST"])
    @login_required
    def create_category():
        form = CategoryForm()
        if form.validate_on_submit():
            c = Category(name=form.name.data.strip(), user_id=current_user.id)
            db.session.add(c)
            db.session.commit()
            flash("Category created.", "success")
            return redirect(url_for("categories"))
        return render_template("categories/create_edit.html", form=form, mode="create")

    @app.route("/categories/<int:cat_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_category(cat_id):
        c = Category.query.filter_by(id=cat_id, user_id=current_user.id).first_or_404()
        form = CategoryForm(obj=c)
        if form.validate_on_submit():
            c.name = form.name.data.strip()
            db.session.commit()
            flash("Category updated.", "success")
            return redirect(url_for("categories"))
        return render_template("categories/create_edit.html", form=form, mode="edit")

    @app.route("/categories/<int:cat_id>/delete", methods=["POST"])
    @login_required
    def delete_category(cat_id):
        c = Category.query.filter_by(id=cat_id, user_id=current_user.id).first_or_404()
        if c.expenses:
            flash("Cannot delete category with expenses. Move or delete related expenses first.", "warning")
            return redirect(url_for("categories"))
        db.session.delete(c)
        db.session.commit()
        flash("Category deleted.", "info")
        return redirect(url_for("categories"))

    # -------- EXPENSE CRUD + FILTERS --------
    def _expense_filters_query():
        q = Expense.query.join(Category).filter(Expense.user_id == current_user.id)
        month = request.args.get("month")
        year = request.args.get("year")
        cat_id = request.args.get("category")
        search = request.args.get("q")

        if month:
            q = q.filter(db.extract("month", Expense.date) == int(month))
        if year:
            q = q.filter(db.extract("year", Expense.date) == int(year))
        if cat_id:
            q = q.filter(Expense.category_id == int(cat_id))
        if search:
            like = f"%{search.lower()}%"
            q = q.filter(db.func.lower(Expense.description).like(like))

        return q.order_by(Expense.date.desc(), Expense.id.desc())

    @app.route("/expenses")
    @login_required
    def list_expenses():
        q = _expense_filters_query()
        expenses = q.all()
        categories = Category.query.filter_by(user_id=current_user.id).order_by(Category.name.asc()).all()
        # For quick monthly total
        total = round(sum(float(e.amount) for e in expenses), 2)
        return render_template("expenses/list.html", expenses=expenses, categories=categories, total=total)

    @app.route("/expenses/create", methods=["GET", "POST"])
    @login_required
    def create_expense():
        form = ExpenseForm()
        form.category.choices = [(c.id, c.name) for c in Category.query.filter_by(user_id=current_user.id).all()]
        if request.method == "GET" and not form.date.data:
            form.date.data = date.today()
        if form.validate_on_submit():
            exp = Expense(
                amount=form.amount.data,
                date=form.date.data,
                description=form.description.data,
                category_id=form.category.data,
                payment_method=form.payment_method.data or None,
                user_id=current_user.id,
            )
            db.session.add(exp)
            db.session.commit()
            flash("Expense added.", "success")
            return redirect(url_for("list_expenses"))
        return render_template("expenses/create_edit.html", form=form, mode="create")

    @app.route("/expenses/<int:exp_id>/edit", methods=["GET", "POST"])
    @login_required
    def edit_expense(exp_id):
        exp = Expense.query.filter_by(id=exp_id, user_id=current_user.id).first_or_404()
        form = ExpenseForm(obj=exp)
        form.category.choices = [(c.id, c.name) for c in Category.query.filter_by(user_id=current_user.id).all()]
        if form.validate_on_submit():
            exp.amount = form.amount.data
            exp.date = form.date.data
            exp.description = form.description.data
            exp.category_id = form.category.data
            exp.payment_method = form.payment_method.data or None
            db.session.commit()
            flash("Expense updated.", "success")
            return redirect(url_for("list_expenses"))
        return render_template("expenses/create_edit.html", form=form, mode="edit")

    @app.route("/expenses/<int:exp_id>/delete", methods=["POST"])
    @login_required
    def delete_expense(exp_id):
        exp = Expense.query.filter_by(id=exp_id, user_id=current_user.id).first_or_404()
        db.session.delete(exp)
        db.session.commit()
        flash("Expense deleted.", "info")
        return redirect(url_for("list_expenses"))

    @app.route("/expenses/export_csv")
    @login_required
    def export_expenses_csv():
        q = _expense_filters_query()
        expenses = q.all()
        si = StringIO()
        writer = csv.writer(si)
        writer.writerow(["Date", "Category", "Amount", "Payment Method", "Description"])
        for e in expenses:
            writer.writerow([e.date.isoformat(), e.category.name if e.category else "", f"{e.amount:.2f}", e.payment_method or "", e.description or ""])
        output = make_response(si.getvalue())
        output.headers["Content-Disposition"] = "attachment; filename=expenses.csv"
        output.headers["Content-type"] = "text/csv"
        return output

    return app


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        db.session.commit()   # ✅ force commit
        print("✅ Tables created in:", os.path.join(basedir, "expense_tracker.db"))
    app.run(debug=True)

