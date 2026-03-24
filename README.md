# ⬡ Lend Logic — Loan & Risk Calculation System

A production-ready full-stack web application for loan risk analysis, built with **Flask + MySQL**.

---

## ✨ Features

| Feature | Details |
|---|---|
| **Auth** | Register · Login · Logout · Forgot/Reset Password (email token) |
| **Risk Engine** | 5-factor scoring (credit, DTI, employment, age, existing loans) |
| **User Dashboard** | Stats, Chart.js graphs, recent applications |
| **Admin Panel** | View all users & loans · Approve/Reject with notes |
| **Live Preview** | AJAX risk score calculated while filling form |
| **Security** | bcrypt hashing · session auth · route guards · input validation |
| **3D Frontend** | Glassmorphism · tilt cards · particle animation · CSS transitions |

---

## 🗂 Project Structure

```
lend_logic/
├── app.py                  # App factory & entry point
├── config.py               # Config from .env
├── risk_engine.py          # Risk scoring logic
├── extensions.py           # Flask-Mail instance
├── requirements.txt
├── .env.example            # Copy to .env and fill in
├── database.sql            # Raw MySQL schema
│
├── models/
│   └── __init__.py         # SQLAlchemy ORM (User, Loan)
│
├── routes/
│   ├── auth.py             # Login, register, forgot/reset password
│   ├── main.py             # Dashboard, apply, result, API
│   └── admin.py            # Admin panel routes
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── forgot_password.html
│   ├── reset_password.html
│   ├── dashboard.html
│   ├── apply.html
│   ├── result.html
│   ├── admin/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── loans.html
│   │   └── users.html
│   └── emails/
│       └── reset_password.html
│
└── static/
    ├── css/
    │   └── main.css        # Glassmorphism + 3D + animations
    └── js/
        └── main.js         # Tilt, counters, live risk preview
```

---

## ⚙️ Setup Instructions

### 1. Clone & install

```bash
git clone <your-repo-url>
cd lend_logic
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your MySQL credentials and mail settings
```

### 3. Create the database

```sql
-- In MySQL shell:
SOURCE database.sql;
```

Or let SQLAlchemy auto-create tables (schema will match models):
```bash
python -c "from app import create_app; from models import db; app=create_app(); app.app_context().push(); db.create_all()"
```

### 4. Create admin account

```python
from app import create_app
from models import db, User
app = create_app()
with app.app_context():
    admin = User(name="Admin", email="admin@lendlogic.com", role="admin")
    admin.set_password("Admin@1234")
    db.session.add(admin)
    db.session.commit()
    print("Admin created.")
```

### 5. Run

```bash
python app.py
# Visit: http://localhost:5000
```

---

## 🔐 Default Admin Credentials

| Email | Password |
|---|---|
| admin@lendlogic.com | Admin@1234 |

> ⚠️ Change these immediately in production.

---

## 🧮 Risk Scoring Model

| Factor | Weight | Notes |
|---|---|---|
| Credit Score | 30 pts | 300–850 range |
| Debt-to-Income | 25 pts | loan_amount / annual_income |
| Employment Status | 20 pts | employed=0, unemployed=20 |
| Age | 10 pts | 36–55 is optimal range |
| Existing Loans | 15 pts | 0=best, 4+=worst |

**Risk Categories:**
- 🟢 **Low** — Score 0–35 — High approval probability
- 🟡 **Medium** — Score 36–65 — Conditional approval
- 🔴 **High** — Score 66–100 — Likely rejection

---

## 🌐 API Endpoints

| Method | Route | Auth | Description |
|---|---|---|---|
| GET | `/` | — | Redirect to login |
| GET/POST | `/login` | — | User login |
| GET/POST | `/register` | — | New account |
| GET | `/logout` | User | Clear session |
| GET/POST | `/forgot-password` | — | Request reset email |
| GET/POST | `/reset-password/<token>` | — | Set new password |
| GET | `/dashboard` | User | User dashboard |
| GET/POST | `/apply` | User | Loan application |
| GET | `/result/<id>` | User | View loan result |
| POST | `/api/risk-preview` | User | Live JSON risk score |
| GET | `/admin/dashboard` | Admin | Admin overview |
| GET | `/admin/loans` | Admin | All loans (filterable) |
| POST | `/admin/loans/<id>/review` | Admin | Approve/Reject loan |
| GET | `/admin/users` | Admin | All users |

---

## 🚀 Production Deployment

1. Set `debug=False` in `app.py`
2. Use **Gunicorn**: `gunicorn -w 4 "app:create_app()"`
3. Put **Nginx** in front as reverse proxy
4. Use a managed MySQL service (PlanetScale, RDS, etc.)
5. Store secrets in environment variables (never commit `.env`)
6. Enable HTTPS via Let's Encrypt / Certbot

---

## 🛠 Tech Stack

- **Backend**: Python 3.11+ · Flask 3 · SQLAlchemy · Flask-Bcrypt · Flask-Mail
- **Database**: MySQL 8+
- **Frontend**: Vanilla HTML/CSS/JS · Chart.js · Phosphor Icons
- **Design**: Dark Glassmorphism · 3D CSS Tilt · Particle Canvas · CSS Animations

## Author: Aditi Chaudhuri
