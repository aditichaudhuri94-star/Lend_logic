"""routes/auth.py — Authentication routes"""
import secrets
from datetime import datetime, timedelta
from flask import (Blueprint, render_template, request,
                   redirect, url_for, flash, session)
from flask_mail import Message
from models import db, User
from extensions import mail

auth_bp = Blueprint("auth", __name__)


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        user = User.query.get(session["user_id"])
        if not user or user.role != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)
    return decorated


# ── Register ──────────────────────────────────────────────
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name     = request.form.get("name",     "").strip()
        email    = request.form.get("email",    "").strip().lower()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm",  "")

        # Validation
        errors = []
        if not name:            errors.append("Name is required.")
        if not email:           errors.append("Email is required.")
        if len(password) < 8:   errors.append("Password must be at least 8 characters.")
        if password != confirm: errors.append("Passwords do not match.")
        if User.query.filter_by(email=email).first():
            errors.append("An account with that email already exists.")

        if errors:
            for e in errors: flash(e, "danger")
            return render_template("register.html")

        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


# ── Login ─────────────────────────────────────────────────
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Invalid credentials.", "danger")
            return render_template("login.html")

        session.permanent = True
        session["user_id"]   = user.id
        session["user_name"] = user.name
        session["user_role"] = user.role

        if user.role == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


# ── Logout ────────────────────────────────────────────────
@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


# ── Forgot Password ───────────────────────────────────────
@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user  = User.query.filter_by(email=email).first()

        # Always show same message to prevent email enumeration
        flash("If that email exists, a reset link has been sent.", "info")

        if user:
            token = secrets.token_urlsafe(32)
            user.reset_token   = token
            user.reset_expires = datetime.utcnow() + timedelta(hours=1)
            db.session.commit()

            reset_url = url_for("auth.reset_password", token=token, _external=True)
            try:
                msg = Message(
                    subject="Lend Logic — Password Reset",
                    recipients=[user.email],
                    html=render_template("emails/reset_password.html",
                                         user=user, reset_url=reset_url),
                )
                mail.send(msg)
            except Exception:
                pass   # silently fail so UX message stays consistent

        return redirect(url_for("auth.login"))

    return render_template("forgot_password.html")


# ── Reset Password ────────────────────────────────────────
@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    user = User.query.filter_by(reset_token=token).first()

    if not user or (user.reset_expires and user.reset_expires < datetime.utcnow()):
        flash("This reset link is invalid or has expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm",  "")

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "danger")
            return render_template("reset_password.html", token=token)
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("reset_password.html", token=token)

        user.set_password(password)
        user.reset_token   = None
        user.reset_expires = None
        db.session.commit()
        flash("Password updated! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("reset_password.html", token=token)
