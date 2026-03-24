"""models/__init__.py — SQLAlchemy ORM models for Lend Logic"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

db    = SQLAlchemy()
bcrypt = Bcrypt()


class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer,      primary_key=True)
    name          = db.Column(db.String(120),  nullable=False)
    email         = db.Column(db.String(191),  nullable=False, unique=True)
    password_hash = db.Column(db.String(255),  nullable=False)
    role          = db.Column(db.Enum("user", "admin"), nullable=False, default="user")
    reset_token   = db.Column(db.String(255),  nullable=True)
    reset_expires = db.Column(db.DateTime,     nullable=True)
    created_at    = db.Column(db.DateTime,     default=datetime.utcnow)

    loans = db.relationship("Loan", foreign_keys="Loan.user_id",
                            backref="applicant", lazy="dynamic")

    # ── helpers ─────────────────────────────────────────────
    def set_password(self, plain: str):
        self.password_hash = bcrypt.generate_password_hash(plain).decode("utf-8")

    def check_password(self, plain: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, plain)

    def to_dict(self):
        return {
            "id":         self.id,
            "name":       self.name,
            "email":      self.email,
            "role":       self.role,
            "created_at": self.created_at.isoformat(),
        }


class Loan(db.Model):
    __tablename__ = "loans"

    id                   = db.Column(db.Integer,       primary_key=True)
    user_id              = db.Column(db.Integer,       db.ForeignKey("users.id"), nullable=False)
    # inputs
    income               = db.Column(db.Numeric(14,2), nullable=False)
    employment_status    = db.Column(db.Enum("employed","self_employed","unemployed","student"),
                                     nullable=False)
    existing_loans       = db.Column(db.Integer,       nullable=False, default=0)
    age                  = db.Column(db.Integer,       nullable=False)
    credit_score         = db.Column(db.Integer,       nullable=False)
    loan_amount          = db.Column(db.Numeric(14,2), nullable=False)
    loan_purpose         = db.Column(db.String(120),   nullable=True)
    loan_tenure_years    = db.Column(db.Integer,       nullable=False, default=1)
    monthly_installment  = db.Column(db.Numeric(14,2), nullable=True)
    # computed
    risk_score           = db.Column(db.Numeric(5,2),  nullable=False)
    risk_category        = db.Column(db.Enum("Low","Medium","High"), nullable=False)
    approval_probability = db.Column(db.Numeric(5,2),  nullable=False)
    # decision
    status               = db.Column(db.Enum("pending","approved","rejected"),
                                     nullable=False, default="pending")
    admin_note           = db.Column(db.Text,          nullable=True)
    reviewed_by          = db.Column(db.Integer,       db.ForeignKey("users.id"), nullable=True)
    reviewed_at          = db.Column(db.DateTime,      nullable=True)
    created_at           = db.Column(db.DateTime,      default=datetime.utcnow)

    reviewer = db.relationship("User", foreign_keys=[reviewed_by])

    def to_dict(self):
        return {
            "id":                   self.id,
            "user_id":              self.user_id,
            "income":               float(self.income),
            "employment_status":    self.employment_status,
            "existing_loans":       self.existing_loans,
            "age":                  self.age,
            "credit_score":         self.credit_score,
            "loan_amount":          float(self.loan_amount),
            "loan_purpose":         self.loan_purpose,
            "loan_tenure_years":    self.loan_tenure_years,
            "monthly_installment":  float(self.monthly_installment) if self.monthly_installment else None,
            "risk_score":           float(self.risk_score),
            "risk_category":        self.risk_category,
            "approval_probability": float(self.approval_probability),
            "status":               self.status,
            "admin_note":           self.admin_note,
            "created_at":           self.created_at.isoformat(),
        }
