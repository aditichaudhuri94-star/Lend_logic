"""routes/admin.py — Admin panel routes"""
from datetime import datetime
from flask import (Blueprint, render_template, request,
                   redirect, url_for, flash, session, jsonify)
from models import db, Loan, User
from routes.auth import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    total_users  = User.query.filter_by(role="user").count()
    total_loans  = Loan.query.count()
    pending      = Loan.query.filter_by(status="pending").count()
    approved     = Loan.query.filter_by(status="approved").count()
    rejected     = Loan.query.filter_by(status="rejected").count()
    recent_loans = (Loan.query
                    .order_by(Loan.created_at.desc())
                    .limit(10).all())

    risk_dist = {"Low": 0, "Medium": 0, "High": 0}
    for l in Loan.query.all():
        risk_dist[l.risk_category] += 1

    return render_template(
        "admin/dashboard.html",
        total_users=total_users, total_loans=total_loans,
        pending=pending, approved=approved, rejected=rejected,
        recent_loans=recent_loans, risk_dist=risk_dist,
    )


@admin_bp.route("/users")
@admin_required
def users():
    users = User.query.filter_by(role="user").order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/loans")
@admin_required
def loans():
    status = request.args.get("status", "all")
    q = Loan.query
    if status in ("pending", "approved", "rejected"):
        q = q.filter_by(status=status)
    loans = q.order_by(Loan.created_at.desc()).all()
    return render_template("admin/loans.html", loans=loans, current_status=status)


@admin_bp.route("/loans/<int:loan_id>/review", methods=["POST"])
@admin_required
def review_loan(loan_id):
    loan       = Loan.query.get_or_404(loan_id)
    decision   = request.form.get("decision")     # "approved" | "rejected"
    admin_note = request.form.get("admin_note", "").strip()

    if decision not in ("approved", "rejected"):
        flash("Invalid decision.", "danger")
        return redirect(url_for("admin.loans"))

    loan.status      = decision
    loan.admin_note  = admin_note
    loan.reviewed_by = session["user_id"]
    loan.reviewed_at = datetime.utcnow()
    db.session.commit()

    flash(f"Loan #{loan_id} has been {decision}.", "success")
    return redirect(url_for("admin.loans"))


@admin_bp.route("/api/stats")
@admin_required
def stats_api():
    """JSON endpoint for admin chart data"""
    from sqlalchemy import func
    monthly = (db.session.query(
                   func.date_format(Loan.created_at, "%Y-%m").label("month"),
                   func.count().label("count"))
               .group_by("month")
               .order_by("month")
               .limit(12).all())
    return jsonify({
        "monthly_labels": [r.month for r in monthly],
        "monthly_counts": [r.count for r in monthly],
    })
