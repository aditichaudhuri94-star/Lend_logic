"""routes/main.py — User-facing routes"""
from flask import (Blueprint, render_template, request,
                   redirect, url_for, flash, session, jsonify)
from models import db, Loan, User
from risk_engine import calculate_risk
from routes.auth import login_required

main_bp = Blueprint("main", __name__)


# ── Dashboard ─────────────────────────────────────────────
@main_bp.route("/dashboard")
@login_required
def dashboard():
    uid   = session["user_id"]
    loans = Loan.query.filter_by(user_id=uid).order_by(Loan.created_at.desc()).all()

    total    = len(loans)
    approved = sum(1 for l in loans if l.status == "approved")
    rejected = sum(1 for l in loans if l.status == "rejected")
    pending  = sum(1 for l in loans if l.status == "pending")
    recent   = loans[:5]

    # Chart data — risk distribution
    risk_counts = {"Low": 0, "Medium": 0, "High": 0}
    for l in loans:
        risk_counts[l.risk_category] += 1

    return render_template(
        "dashboard.html",
        total=total, approved=approved, rejected=rejected, pending=pending,
        recent=recent, risk_counts=risk_counts,
    )


# ── Apply for Loan ────────────────────────────────────────
@main_bp.route("/apply", methods=["GET", "POST"])
@login_required
def apply():
    if request.method == "POST":
        try:
            income            = float(request.form["income"])
            employment_status = request.form["employment_status"]
            existing_loans    = int(request.form["existing_loans"])
            age               = int(request.form["age"])
            credit_score      = int(request.form["credit_score"])
            loan_amount       = float(request.form["loan_amount"])
            loan_purpose      = request.form.get("loan_purpose", "").strip()
            loan_tenure_years = int(request.form["loan_tenure_years"])
        except (KeyError, ValueError):
            flash("Please fill in all fields correctly.", "danger")
            return render_template("apply.html")

        # Input bounds
        if not (18 <= age <= 100):
            flash("Age must be between 18 and 100.", "danger")
            return render_template("apply.html")
        if not (300 <= credit_score <= 850):
            flash("Credit score must be between 300 and 850.", "danger")
            return render_template("apply.html")
        if income <= 0 or loan_amount <= 0:
            flash("Income and loan amount must be positive.", "danger")
            return render_template("apply.html")
        if not (1 <= loan_tenure_years <= 30):
            flash("Loan tenure must be between 1 and 30 years.", "danger")
            return render_template("apply.html")

        # ── Calculate EMI ────────────────────────────────────
        # Using standard EMI formula: EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        # Assume average interest rate based on risk (calculated after risk score)
        annual_rate   = 0.12   # default 12% p.a., adjusted after risk calc
        monthly_rate  = annual_rate / 12
        n_months      = loan_tenure_years * 12
        if monthly_rate > 0:
            emi = loan_amount * monthly_rate * (1 + monthly_rate)**n_months / ((1 + monthly_rate)**n_months - 1)
        else:
            emi = loan_amount / n_months

        result = calculate_risk(
            income=income,
            employment_status=employment_status,
            existing_loans=existing_loans,
            age=age,
            credit_score=credit_score,
            loan_amount=loan_amount,
        )

        loan = Loan(
            user_id=session["user_id"],
            income=income,
            employment_status=employment_status,
            existing_loans=existing_loans,
            age=age,
            credit_score=credit_score,
            loan_amount=loan_amount,
            loan_purpose=loan_purpose,
            loan_tenure_years=loan_tenure_years,
            monthly_installment=round(emi, 2),
            risk_score=result.risk_score,
            risk_category=result.risk_category,
            approval_probability=result.approval_probability,
        )
        db.session.add(loan)
        db.session.commit()

        return redirect(url_for("main.result", loan_id=loan.id))

    return render_template("apply.html")


# ── Loan Result ───────────────────────────────────────────
@main_bp.route("/result/<int:loan_id>")
@login_required
def result(loan_id):
    loan = Loan.query.filter_by(id=loan_id, user_id=session["user_id"]).first_or_404()
    return render_template("result.html", loan=loan)


# ── API: Risk Preview (AJAX) ──────────────────────────────
@main_bp.route("/api/risk-preview", methods=["POST"])
@login_required
def risk_preview():
    data = request.get_json(silent=True) or {}
    try:
        loan_amount       = float(data["loan_amount"])
        loan_tenure_years = int(data.get("loan_tenure_years", 1))
        result = calculate_risk(
            income=float(data["income"]),
            employment_status=data["employment_status"],
            existing_loans=int(data["existing_loans"]),
            age=int(data["age"]),
            credit_score=int(data["credit_score"]),
            loan_amount=loan_amount,
        )
        # EMI calculation
        annual_rate  = 0.12
        monthly_rate = annual_rate / 12
        n_months     = loan_tenure_years * 12
        if monthly_rate > 0 and n_months > 0:
            emi = loan_amount * monthly_rate * (1 + monthly_rate)**n_months / ((1 + monthly_rate)**n_months - 1)
        else:
            emi = loan_amount / max(n_months, 1)

        return jsonify({
            "risk_score":           result.risk_score,
            "risk_category":        result.risk_category,
            "approval_probability": result.approval_probability,
            "breakdown":            result.breakdown,
            "monthly_emi":          round(emi, 2),
            "total_payable":        round(emi * n_months, 2),
            "total_interest":       round((emi * n_months) - loan_amount, 2),
        })
    except (KeyError, ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400
