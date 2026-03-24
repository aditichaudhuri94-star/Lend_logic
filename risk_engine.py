"""
risk_engine.py — Advanced Loan Risk Scoring for Lend Logic
─────────────────────────────────────────────────────────────
Scoring model (0 = best, 100 = worst):

  Component            Weight   Max Penalty
  ─────────────────────────────────────────
  Credit Score         30 pts   (score < 400 → 30, 400-550 → 20, …)
  Debt-to-Income       25 pts
  Employment Status    20 pts
  Age Risk             10 pts
  Existing Loans       15 pts
  ─────────────────────────────────────────
  Total                100 pts

Risk Category:   0–35 → Low | 36–65 → Medium | 66–100 → High
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class RiskResult:
    risk_score:           float
    risk_category:        str        # "Low" | "Medium" | "High"
    approval_probability: float      # 0–100 %
    breakdown:            dict       # per-component scores for UI display


def calculate_risk(
    income:            float,
    employment_status: str,    # employed | self_employed | unemployed | student
    existing_loans:    int,
    age:               int,
    credit_score:      int,
    loan_amount:       float,
) -> RiskResult:
    """
    Returns a RiskResult with risk_score, category, approval probability,
    and per-component breakdown.
    """
    score = 0.0
    breakdown: dict[str, float] = {}

    # ── 1. Credit Score (30 pts) ─────────────────────────────
    cs = max(300, min(credit_score, 850))
    if   cs >= 750: cs_penalty = 0
    elif cs >= 700: cs_penalty = 6
    elif cs >= 650: cs_penalty = 12
    elif cs >= 600: cs_penalty = 18
    elif cs >= 550: cs_penalty = 22
    elif cs >= 450: cs_penalty = 26
    else:           cs_penalty = 30
    score += cs_penalty
    breakdown["credit_score"] = cs_penalty

    # ── 2. Debt-to-Income Ratio (25 pts) ────────────────────
    annual_income = max(income, 1)
    dti = (loan_amount / annual_income) * 100 if annual_income else 100
    if   dti <= 20:  dti_penalty = 0
    elif dti <= 35:  dti_penalty = 5
    elif dti <= 50:  dti_penalty = 12
    elif dti <= 75:  dti_penalty = 18
    elif dti <= 100: dti_penalty = 22
    else:            dti_penalty = 25
    score += dti_penalty
    breakdown["debt_to_income"] = dti_penalty

    # ── 3. Employment Status (20 pts) ───────────────────────
    emp_map = {
        "employed":      0,
        "self_employed": 8,
        "student":       14,
        "unemployed":    20,
    }
    emp_penalty = emp_map.get(employment_status.lower(), 20)
    score += emp_penalty
    breakdown["employment"] = emp_penalty

    # ── 4. Age Risk (10 pts) ─────────────────────────────────
    if   18 <= age <= 25: age_penalty = 8   # less credit history
    elif 26 <= age <= 35: age_penalty = 2
    elif 36 <= age <= 55: age_penalty = 0
    elif 56 <= age <= 65: age_penalty = 4
    else:                 age_penalty = 10  # <18 or >65
    score += age_penalty
    breakdown["age"] = age_penalty

    # ── 5. Existing Loans (15 pts) ───────────────────────────
    if   existing_loans == 0: loan_penalty = 0
    elif existing_loans == 1: loan_penalty = 5
    elif existing_loans == 2: loan_penalty = 9
    elif existing_loans == 3: loan_penalty = 12
    else:                     loan_penalty = 15
    score += loan_penalty
    breakdown["existing_loans"] = loan_penalty

    # ── Normalise & categorise ───────────────────────────────
    risk_score = round(min(score, 100), 2)

    if   risk_score <= 35: category = "Low"
    elif risk_score <= 65: category = "Medium"
    else:                  category = "High"

    # Approval probability: inverse sigmoid-ish mapping
    approval_prob = round(max(5.0, 100.0 - risk_score * 0.95), 2)

    return RiskResult(
        risk_score=risk_score,
        risk_category=category,
        approval_probability=approval_prob,
        breakdown=breakdown,
    )
