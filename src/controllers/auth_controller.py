from datetime import datetime, timedelta
from functools import wraps
import bcrypt
import jwt
from flask import Blueprint, current_app, flash, make_response, redirect, render_template, request, url_for
from models import db
from models.user_course import User

auth_bp = Blueprint("auth", __name__)

def generate_token(user):
    payload = {
        "user_id": user.id,
        "role": user.role,
        "full_name": user.full_name,
        "exp": datetime.utcnow() + timedelta(hours=current_app.config.get("JWT_EXPIRATION_HOURS", 4))
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")

def get_current_user():
    token = request.cookies.get("access_token")
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1]
    if not token:
        return None
    try:
        data = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
        return db.session.get(User, data["user_id"])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                flash("Please log in to continue.", "warning")
                return redirect(url_for("auth.login_page"))
            if role and user.role != role:
                flash("Access denied for your role.", "danger")
                return redirect(url_for("course.dashboard"))
            return f(user, *args, **kwargs)
        return wrapper
    return decorator

@auth_bp.route("/register", methods=["GET"])
def register_page():
    if get_current_user():
        return redirect(url_for("course.dashboard"))
    return render_template("register.html")

@auth_bp.route("/register", methods=["POST"])
def register():
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    role = request.form.get("role", "").strip().lower()

    if not full_name or not email or not password or role not in ("student", "instructor"):
        flash("Please fill in all fields and select a valid role.", "danger")
        return redirect(url_for("auth.register_page"))

    if User.query.filter_by(email=email).first():
        flash("Email is already registered.", "danger")
        return redirect(url_for("auth.register_page"))

    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    new_user = User(full_name=full_name, email=email, password_hash=hashed_pw, role=role)
    db.session.add(new_user)
    db.session.commit()

    flash("Account created successfully. Please log in.", "success")
    return redirect(url_for("auth.login_page"))

@auth_bp.route("/login", methods=["GET"])
def login_page():
    if get_current_user():
        return redirect(url_for("course.dashboard"))
    return render_template("login.html")

@auth_bp.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.checkpw(password.encode("utf-8"), user.password_hash.encode("utf-8")):
        flash("Invalid email or password.", "danger")
        return redirect(url_for("auth.login_page"))

    token = generate_token(user)
    response = make_response(redirect(url_for("course.dashboard")))
    response.set_cookie("access_token", token, httponly=True, samesite="Lax")
    return response

@auth_bp.route("/logout", methods=["GET"])
def logout():
    response = make_response(redirect(url_for("auth.login_page")))
    response.delete_cookie("access_token")
    flash("You have been logged out.", "info")
    return response