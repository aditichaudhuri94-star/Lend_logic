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

![Lend_logic](https://github.com/user-attachments/assets/8e0820d3-3d2f-4683-91af-da9c305510e9)

![Lend_logic0](https://github.com/user-attachments/assets/1a851fc7-de93-478e-bfd1-59eafe920a3f)

![Lend_logic1](https://github.com/user-attachments/assets/92de31f1-a5be-4af6-a100-c4878389a785)

![Lend_logic2](https://github.com/user-attachments/assets/09773804-d0cf-42fa-baa8-9819ab2f39bd)

![Lend_logic3](https://github.com/user-attachments/assets/c71c4cce-bfbe-4a56-a4bf-4c998d57869d)

![Lend_logic4](https://github.com/user-attachments/assets/33019c72-6cca-44dc-9134-1aa7787c7c9d)

![Lend_logic5](https://github.com/user-attachments/assets/fda37a6c-54d7-41e4-97b9-baa77f037141)

![Lend_logic6](https://github.com/user-attachments/assets/17ac56ef-7abb-4b45-81cb-40af35986449)

![Lend_logic7](https://github.com/user-attachments/assets/bf911782-fc76-4c35-8c1b-e04e7f646efd)

![Lend_logic8](https://github.com/user-attachments/assets/cd72f0ba-4aa0-4477-9044-1b83ff6dae9f)

![Lend_logic9](https://github.com/user-attachments/assets/4cc37c6d-01e1-470f-b1e0-71c051d37614)

![Lend_logic10](https://github.com/user-attachments/assets/d950efd3-2a50-42a3-8c97-d719c8b9c37e)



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
