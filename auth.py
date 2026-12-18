"""Secure authentication, password recovery and admin user management."""
import hashlib, hmac, os, re, secrets, smtplib, sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urlencode
import streamlit as st
from dotenv import load_dotenv
load_dotenv()
DB=Path(os.getenv('AUTH_DB_PATH',str(Path(__file__).with_name('users.db')))); ITER=600_000
EMAIL=re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$'); ROLES=('user','admin')
def db():
    DB.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB,timeout=20); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); c.execute('PRAGMA journal_mode=WAL'); return c
def init_db():
    with closing(db()) as c:
        c.execute('''CREATE TABLE IF NOT EXISTS users(email TEXT PRIMARY KEY,name TEXT NOT NULL,password_salt BLOB NOT NULL,password_hash BLOB NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,role TEXT NOT NULL DEFAULT 'user',is_active INTEGER NOT NULL DEFAULT 1)''')
        cols={r['name'] for r in c.execute('PRAGMA table_info(users)')}
        if 'role' not in cols: c.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")
        if 'is_active' not in cols: c.execute('ALTER TABLE users ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1')
        c.execute('''CREATE TABLE IF NOT EXISTS password_resets(token_hash TEXT PRIMARY KEY,email TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,expires_at TEXT NOT NULL,used INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
        admin=os.getenv('ADMIN_EMAIL','').strip().lower()
        if admin: c.execute("UPDATE users SET role='admin' WHERE email=?",(admin,))
        c.commit()
def phash(p,s): return hashlib.pbkdf2_hmac('sha256',p.encode(),s,ITER)
def register_user(name,email,password):
    name=name.strip(); email=email.strip().lower()
    if not name or len(name)>80: raise ValueError('Enter your name (up to 80 characters).')
    if not EMAIL.fullmatch(email): raise ValueError('Enter a valid email address.')
    if len(password)<8 or len(password)>128: raise ValueError('Use a password between 8 and 128 characters.')
    init_db(); salt=secrets.token_bytes(16); role='admin' if email==os.getenv('ADMIN_EMAIL','').strip().lower() else 'user'
    try:
        with closing(db()) as c: c.execute('INSERT INTO users(email,name,password_salt,password_hash,role) VALUES(?,?,?,?,?)',(email,name,salt,phash(password,salt),role)); c.commit()
    except sqlite3.IntegrityError as e: raise ValueError('An account with this email already exists.') from e
    return email
def authenticate_user(email,password):
    email=email.strip().lower()
    if not EMAIL.fullmatch(email) or not password or len(password)>128: return None
    init_db()
    with closing(db()) as c: r=c.execute('SELECT password_salt,password_hash,is_active FROM users WHERE email=?',(email,)).fetchone()
    if not r: phash(password,bytes(16)); return None
    return email if r['is_active'] and hmac.compare_digest(phash(password,r['password_salt']),r['password_hash']) else None
def get_user(email):
    init_db()
    with closing(db()) as c: r=c.execute('SELECT email,name,role,is_active,created_at FROM users WHERE email=?',(email.lower(),)).fetchone()
    return dict(r) if r else None
def is_admin(email):
    u=get_user(email) if email else None; return bool(u and u['role']=='admin' and u['is_active'])
def list_users():
    init_db()
    with closing(db()) as c: return [dict(r) for r in c.execute('SELECT email,name,role,is_active,created_at FROM users ORDER BY created_at DESC')]
def update_user(email,name,role,active):
    if role not in ROLES or not name.strip() or len(name)>80: raise ValueError('Enter a valid name and role.')
    with closing(db()) as c: c.execute('UPDATE users SET name=?,role=?,is_active=? WHERE email=?',(name.strip(),role,int(active),email.lower())); c.commit()
def delete_user(email):
    with closing(db()) as c: c.execute('DELETE FROM users WHERE email=?',(email.lower(),)); c.commit()
def _send_email(to,subject,body):
    host=os.getenv('SMTP_HOST'); port=int(os.getenv('SMTP_PORT','587')); sender=os.getenv('SMTP_FROM') or os.getenv('SMTP_USER'); user=os.getenv('SMTP_USER'); password=os.getenv('SMTP_PASSWORD')
    if not all((host,sender,user,password)): raise RuntimeError('Email is not configured. Add SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD and SMTP_FROM to deployment secrets.')
    msg=EmailMessage(); msg['Subject']=subject; msg['From']=sender; msg['To']=to; msg.set_content(body)
    with smtplib.SMTP(host,port,timeout=20) as s: s.starttls(); s.login(user,password); s.send_message(msg)
def request_password_reset(email,base_url):
    email=email.strip().lower()
    if not EMAIL.fullmatch(email): raise ValueError('Enter a valid email address.')
    init_db()
    with closing(db()) as c:
        u=c.execute('SELECT is_active FROM users WHERE email=?',(email,)).fetchone()
        if not u or not u['is_active']: return
        recent=c.execute("SELECT created_at FROM password_resets WHERE email=? ORDER BY created_at DESC LIMIT 1",(email,)).fetchone()
        if recent:
            try:
                if datetime.now(timezone.utc)-datetime.fromisoformat(recent['created_at']).replace(tzinfo=timezone.utc)<timedelta(seconds=60): return
            except ValueError: pass
        c.execute('DELETE FROM password_resets WHERE expires_at < ?',((datetime.now(timezone.utc)-timedelta(days=1)).isoformat(),))
        token=secrets.token_urlsafe(36); th=hashlib.sha256(token.encode()).hexdigest(); exp=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat()
        c.execute('INSERT INTO password_resets(token_hash,email,expires_at) VALUES(?,?,?)',(th,email,exp)); c.commit()
    url=base_url.split('?')[0]+'?'+urlencode({'view':'reset_password','token':token})
    _send_email(email,'Reset your AI Interviewer password',f'This one-time link expires in 30 minutes:\n\n{url}\n\nIf you did not request this, ignore this email.')
def reset_password(token,password):
    if len(password)<8 or len(password)>128: raise ValueError('Use a password between 8 and 128 characters.')
    th=hashlib.sha256(token.encode()).hexdigest(); init_db()
    with closing(db()) as c:
        r=c.execute('SELECT email,expires_at,used FROM password_resets WHERE token_hash=?',(th,)).fetchone()
        if not r or r['used'] or datetime.fromisoformat(r['expires_at'])<datetime.now(timezone.utc): raise ValueError('This reset link is invalid or expired. Request a new one.')
        salt=secrets.token_bytes(16); c.execute('UPDATE users SET password_salt=?,password_hash=? WHERE email=?',(salt,phash(password,salt),r['email'])); c.execute('UPDATE password_resets SET used=1 WHERE email=?',(r['email'],)); c.commit()
def _styles(): st.markdown('''<style>[data-testid="stAppViewContainer"]{background:linear-gradient(135deg,#f3f8ff,#fff 58%,#f8fbff)}[data-testid="stMainBlockContainer"]{max-width:1120px;padding-top:2rem}[data-testid="stForm"]{padding:1.4rem;border:1px solid #e2e8f0;border-radius:18px;background:#fff}.auth-panel{min-height:330px;padding:2rem;border:1px solid #dbeafe;border-radius:20px;background:linear-gradient(145deg,#eff6ff,#fff 72%)}.auth-panel h2{color:#0f172a}.auth-panel p,.auth-panel li{color:#475569;line-height:1.7}</style>''',unsafe_allow_html=True)
def _intro(signup=False): st.markdown(f"<div class='auth-panel'><h2>{'Create a stronger first impression.' if signup else 'Your next interview starts here.'}</h2><p>Practice interviews, improve your resume and track your skills.</p><ul><li>Resume-based interview questions</li><li>Video and text interview modes</li><li>GenAI resume role-level analysis</li></ul></div>",unsafe_allow_html=True)
def _go(v): st.query_params.clear(); st.query_params['view']=v; st.rerun()
def _enter(email): st.session_state.authenticated_email=email; st.query_params.clear(); st.query_params['view']='interview'; st.rerun()
def render_login():
    _styles(); a,b=st.columns(2,gap='large')
    with a: _intro()
    with b:
        st.title('Welcome back')
        with st.form('login_form'):
            email=st.text_input('Email address'); password=st.text_input('Password',type='password'); ok=st.form_submit_button('Log in',type='primary',use_container_width=True)
        if ok:
            try:
                account=authenticate_user(email,password)
                if account: _enter(account)
                st.error('Email/password is incorrect or the account is inactive.')
            except sqlite3.Error: st.error('Sign-in is temporarily unavailable.')
        if st.button('Forgot password?',use_container_width=True): _go('forgot_password')
        if st.button('Create an account',use_container_width=True): _go('signup')
        if st.button('Try Demo',use_container_width=True): st.query_params.clear(); st.query_params['view']='interview'; st.query_params['demo']='1'; st.rerun()
        if st.button('Back to home'): st.query_params.clear(); st.rerun()
def render_signup():
    _styles(); a,b=st.columns(2,gap='large')
    with a: _intro(True)
    with b:
        st.title('Create your account')
        with st.form('signup_form'):
            name=st.text_input('Full name'); email=st.text_input('Email address'); p=st.text_input('Password (8+ characters)',type='password'); p2=st.text_input('Confirm password',type='password'); ok=st.form_submit_button('Create account',type='primary',use_container_width=True)
        if ok:
            if p!=p2: st.error('Your passwords do not match.')
            else:
                try: _enter(register_user(name,email,p))
                except (ValueError,sqlite3.Error) as e: st.error(str(e))
        if st.button('Already have an account? Log in'): _go('login')
def render_forgot_password():
    _styles(); st.title('Forgot your password?'); st.write('Enter your account email. If it exists, a secure reset link will be sent.')
    with st.form('forgot_form'): email=st.text_input('Email address'); ok=st.form_submit_button('Send reset link',type='primary')
    if ok:
        try: request_password_reset(email,os.getenv('APP_BASE_URL','http://localhost:8501')); st.success('If an active account matches, a reset email has been sent.')
        except Exception as e: st.error(str(e))
    if st.button('Back to login'): _go('login')
def render_reset_password(token):
    _styles(); st.title('Create a new password')
    with st.form('reset_form'): p=st.text_input('New password (8+ characters)',type='password'); p2=st.text_input('Confirm new password',type='password'); ok=st.form_submit_button('Update password',type='primary')
    if ok:
        if p!=p2: st.error('Your passwords do not match.')
        else:
            try: reset_password(token,p); st.success('Password updated. Please log in.'); st.button('Go to login',on_click=lambda:_go('login'))
            except ValueError as e: st.error(str(e))
def render_admin():
    email=st.session_state.get('authenticated_email')
    if not is_admin(email): st.error('Administrator access required.'); return
    st.title('Admin · User Management'); st.caption('Manage user profile, role and access. Passwords are never visible to admins.')
    users=list_users(); st.metric('Total accounts',len(users))
    with st.expander('Create user account'):
        with st.form('admin_create_user'):
            new_name=st.text_input('New user name'); new_email=st.text_input('New user email'); new_password=st.text_input('Temporary password (8+ characters)',type='password'); new_role=st.selectbox('New user role',ROLES); create=st.form_submit_button('Create user')
        if create:
            try:
                created=register_user(new_name,new_email,new_password)
                if new_role=='admin': update_user(created,new_name,new_role,True)
                st.success('Account created. Share the temporary password securely; the user can use Forgot password to set a private password.')
                st.rerun()
            except (ValueError,sqlite3.Error) as e: st.error(str(e))
    if not users: st.info('No accounts yet.'); return
    selected=st.selectbox('Select user',[u['email'] for u in users]); u=next(x for x in users if x['email']==selected)
    with st.form('admin_edit_user'):
        name=st.text_input('Full name',u['name']); role=st.selectbox('Role',ROLES,index=ROLES.index(u['role'])); active=st.checkbox('Account active',bool(u['is_active'])); save=st.form_submit_button('Save changes',type='primary')
    if save:
        if selected==email and (role!='admin' or not active): st.error('You cannot deactivate or demote your own admin account.')
        else: update_user(selected,name,role,active); st.success('User updated.'); st.rerun()
    st.caption('Created: '+u['created_at'])
    if selected!=email and st.button('Delete selected user'): delete_user(selected); st.success('User deleted.'); st.rerun()
    st.subheader('User directory'); st.dataframe([{'Email':x['email'],'Name':x['name'],'Role':x['role'],'Status':'Active' if x['is_active'] else 'Disabled','Created':x['created_at']} for x in users],use_container_width=True,hide_index=True)
    if st.button('Back to application'): _go('interview')
