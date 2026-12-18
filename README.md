<<<<<<< HEAD
# AI Interviewer — deployment-ready package

A Streamlit AI interview practice app with resume-based question generation, video/text interviews, answer scoring, a GenAI-focused Resume Advisor, user accounts, admin user management and email password recovery.

## Quick start (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and add provider, admin and SMTP credentials
streamlit run app.py
```

## Configure administrator
Set `ADMIN_EMAIL` to the email address that should own the administrator account. Sign up with that exact address. Existing accounts with that email are promoted to admin the next time the application initializes its database.

## Configure password reset email
Set `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` and `APP_BASE_URL`. Password reset links expire after 30 minutes and can only be used once. Reset emails are rate-limited per account. For Gmail, use a Google App Password.

## Deployment
See [DEPLOYMENT.md](DEPLOYMENT.md). A Dockerfile and Render Blueprint (`render.yaml`) are included. Keep secrets in your host's environment/secrets settings, not in source control. Use a persistent disk for SQLite; for multi-instance production, migrate to PostgreSQL.
=======
# ai-interviewer-main
Genrative AI Project
>>>>>>> a484356c63cf74d2c5afcfad5f381407c6650999
