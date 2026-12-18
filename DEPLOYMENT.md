# AI Interviewer — deployment guide

## Included updates
- Admin user-management page: view the user directory, edit names, promote/demote user/admin roles, disable/enable accounts and delete accounts. Passwords are never readable by admins.
- Password recovery: one-time, 30-minute reset token emailed through SMTP. Tokens are stored as SHA-256 hashes and invalidated after use.
- GenAI resume advisor: target role plus Beginner/Fresher, Junior, Intermediate, Senior or Lead/Architect experience level. The prompt calibrates GenAI skill expectations to that level and avoids inventing experience.
- Deployment files: Dockerfile, Render Blueprint and environment template.
- SQLite WAL mode, foreign keys, parameterized queries and PBKDF2-SHA256 password hashes.

## Local run
1. Python 3.11+ recommended.
2. `python -m venv .venv`
3. Windows: `.venv\\Scripts\\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`
4. `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and set real keys. Set `ADMIN_EMAIL` to the email that will own the administrator account.
6. Set `APP_BASE_URL=http://localhost:8501` and configure SMTP values to enable password reset emails.
7. `streamlit run app.py`
8. Sign up with the exact `ADMIN_EMAIL`. That account is assigned the admin role. If the account already exists, the role is promoted on next database initialization.

## Deploy to Render (Docker)
1. Push this project folder to a private/public Git repository.
2. In Render, create a Blueprint from the repository and review `render.yaml`.
3. Set `APP_BASE_URL` to the final HTTPS service URL; set `ADMIN_EMAIL`, `GROQ_API_KEY`, `BEY_API_KEY`, `SMTP_USER`, `SMTP_PASSWORD` and `SMTP_FROM` in Render Environment.
4. Deploy, then sign up using the `ADMIN_EMAIL` address.
5. Confirm the service has a persistent disk mounted at `/var/data`; the database is `/var/data/users.db`.

## Important production notes
- Do not commit `.env`, API keys, SMTP credentials or `users.db`.
- SQLite requires a persistent disk and is suitable for a single app instance. For multiple replicas/high write volume, migrate auth storage to managed PostgreSQL before scaling horizontally.
- Configure SMTP before enabling password recovery. Gmail requires a Google App Password with 2-Step Verification.
- Use HTTPS. Keep the admin email mailbox secure. Never expose passwords or reset tokens in admin reports/logs.
- The app still depends on Groq and Beyond Presence credentials and their service availability. Video interviews require the Beyond Presence provider to permit your deployment domain.
- Set Streamlit secrets/environment variables in the hosting dashboard; do not upload real secrets in this ZIP.

## Admin access
The account whose email exactly matches `ADMIN_EMAIL` is granted `admin` role at signup or during database initialization. The Admin button appears for an authenticated administrator in the interview header. Direct `/ ?view=admin` access is also checked server-side.
