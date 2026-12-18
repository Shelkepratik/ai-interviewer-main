"""Dedicated Features page for the AI Interviewer application."""

import streamlit as st


FEATURES_HTML = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Features | AI Interviewer</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{--blue:#2563eb;--blue-dark:#1d4ed8;--navy:#0f172a;--slate:#64748b;--line:#e2e8f0;--soft:#f8fafc}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#fff;color:var(--navy);font-family:Manrope,Arial,sans-serif;-webkit-font-smoothing:antialiased}
a{text-decoration:none;color:inherit}.container{width:min(1120px,calc(100% - 48px));margin:auto}
.nav{height:76px;border-bottom:1px solid var(--line);background:rgba(255,255,255,.96);position:sticky;top:0;z-index:5}
.nav-inner{height:100%;display:flex;align-items:center;justify-content:space-between;gap:24px}.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px;letter-spacing:-.4px}
.brand-mark{width:36px;height:36px;border-radius:10px;background:var(--blue);display:grid;place-items:center;color:white;font-weight:800}
nav{display:flex;gap:14px;align-items:center;color:#475569;font-size:12px;font-weight:800}nav a:hover,.active{color:var(--blue)}
.actions{display:flex;gap:9px}.btn{min-height:42px;padding:0 16px;border-radius:9px;border:1px solid var(--line);background:#fff;color:var(--navy);font:800 13px Manrope,Arial;cursor:pointer}
.btn.primary{background:var(--blue);border-color:var(--blue);color:white}.btn:hover{transform:translateY(-1px)}
.hero{padding:86px 0 66px;text-align:center;background:linear-gradient(180deg,#f8fbff 0%,#fff 100%)}
.eyebrow{display:inline-flex;padding:8px 13px;border:1px solid #dbeafe;border-radius:999px;background:#eff6ff;color:#1d4ed8;font-size:11px;font-weight:800;letter-spacing:.08em}
h1{max-width:800px;margin:22px auto 16px;font-size:52px;line-height:1.1;letter-spacing:-2.6px}h1 span{color:var(--blue)}
.hero p{max-width:700px;margin:auto;color:var(--slate);font-size:16px;line-height:1.8}
.section{padding:28px 0 100px}.section-head{text-align:center;max-width:720px;margin:0 auto 42px}.section-head h2{font-size:32px;letter-spacing:-1.3px;margin:0 0 12px}.section-head p{color:var(--slate);line-height:1.7;margin:0}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.card{min-height:230px;padding:27px;border:1px solid var(--line);border-radius:14px;background:white;transition:.2s ease}.card:hover{transform:translateY(-5px);border-color:#bfdbfe;box-shadow:0 16px 36px rgba(15,23,42,.07)}
.icon{width:46px;height:46px;display:grid;place-items:center;border-radius:11px;background:#eff6ff;color:var(--blue);font-size:21px;font-weight:800;margin-bottom:22px}.card h3{font-size:17px;margin:0 0 10px;letter-spacing:-.3px}.card p{font-size:13px;line-height:1.75;color:var(--slate);margin:0}
.cta{margin:0 auto 90px;padding:46px 28px;border-radius:18px;text-align:center;color:white;background:linear-gradient(135deg,#1d4ed8,#3b82f6)}.cta h2{font-size:30px;letter-spacing:-1px;margin:0 0 10px}.cta p{max-width:650px;margin:0 auto 22px;color:#dbeafe;line-height:1.7;font-size:14px}.cta .btn{background:white;border-color:white;color:#1d4ed8}
footer{border-top:1px solid var(--line);padding:24px 0;color:#64748b;font-size:12px}.footer-inner{display:flex;justify-content:space-between;gap:16px;align-items:center}
@media(max-width:980px){.nav-inner{gap:12px}nav{gap:10px;font-size:11px}.actions{gap:6px}}
@media(max-width:850px){.grid{grid-template-columns:repeat(2,1fr)}nav{gap:9px}.actions{display:none}h1{font-size:42px}}
@media(max-width:580px){.container{width:min(100% - 32px,1120px)}.nav{height:auto;min-height:70px}.nav-inner{flex-wrap:wrap;padding:12px 0}nav{width:100%;justify-content:space-between;gap:8px;font-size:11px}.grid{grid-template-columns:1fr}.hero{padding:60px 0 45px}h1{font-size:36px;letter-spacing:-1.7px}.section-head h2{font-size:27px}.footer-inner{align-items:flex-start;flex-direction:column}}
</style>
</head>
<body>
<header class="nav"><div class="container nav-inner">
<a class="brand" href="#" id="homeLink"><span class="brand-mark">AI</span>AI Interviewer</a>
<nav aria-label="Main navigation"><a href="#" id="homeNav">Home</a><a href="#" id="howNav">How It Works</a><a class="active" href="#features">Features</a><a href="#" id="whyNav">Why AI Interviewer</a><a href="#" id="resumeNav">Resume Advisor</a></nav>
<div class="actions"><button class="btn" id="loginBtn">Log in</button><button class="btn primary" id="demoBtn">Try Demo →</button></div>
</div></header>
<main>
<section class="hero"><div class="container"><span class="eyebrow">BUILT FOR CONFIDENT INTERVIEWS</span><h1>Powerful Features to Make You <span>Interview-Ready.</span></h1><p>Explore the tools that help you prepare for interviews, understand your strengths, identify skill gaps, and improve your resume for your target job role.</p></div></section>
<section class="section" id="features"><div class="container"><div class="section-head"><h2>Everything You Need in One Place</h2><p>A personalized interview preparation experience—from resume analysis to actionable feedback.</p></div>
<div class="grid">
<article class="card"><div class="icon">▤</div><h3>Resume-Based Personalization</h3><p>Upload your resume and target job role to receive interview questions tailored to your experience and career direction.</p></article>
<article class="card"><div class="icon">✦</div><h3>AI-Powered Interviewer</h3><p>Practice with an AI interviewer that helps simulate a focused interview experience.</p></article>
<article class="card"><div class="icon">▣</div><h3>Video &amp; Text Interview Modes</h3><p>Choose between video-based and text-based interviews depending on how you prefer to practice.</p></article>
<article class="card"><div class="icon">☷</div><h3>Answer-by-Answer Feedback</h3><p>Understand what worked, what could be improved, and how to communicate your answers more effectively.</p></article>
<article class="card"><div class="icon">⌕</div><h3>Missing Skills Detection</h3><p>Identify important skills that are missing from your resume compared with your target job role.</p></article>
<article class="card"><div class="icon">◎</div><h3>Personalized Project Recommendation</h3><p>Get a practical project recommendation to help develop relevant skills and strengthen your portfolio.</p></article>
<article class="card"><div class="icon">10</div><h3>10 Interview Questions</h3><p>Practice with a structured set of 10 interview questions in both video and text interview modes.</p></article>
<article class="card"><div class="icon">↗</div><h3>Resume Improvement Suggestions</h3><p>Get suggestions to improve your resume content and create stronger, job-relevant resume bullet points.</p></article>
<article class="card"><div class="icon">✓</div><h3>Personalized Performance Summary</h3><p>Review your interview performance and use the feedback to understand what to work on next.</p></article>
</div></div></section>
<section class="container"><div class="cta"><h2>Ready to Put These Features to Work?</h2><p>Start a mock interview, practice your answers, and discover practical ways to improve your interview readiness.</p><button class="btn" id="startBtn">Start Practicing →</button></div></section>
</main>
<footer><div class="container footer-inner"><strong>AI Interviewer</strong><span>Practice smarter. Interview better. Grow faster.</span><span>© 2026 AI Interviewer. All rights reserved.</span></div></footer>
<script>
function go(view,demo){const u=new URL(window.top.location.href);u.searchParams.set('view',view);if(demo)u.searchParams.set('demo','1');else u.searchParams.delete('demo');window.open(u.toString(),'_blank','noopener,noreferrer')}
document.getElementById('homeLink').onclick=e=>{e.preventDefault();go('home',false)};
document.getElementById('homeNav').onclick=e=>{e.preventDefault();go('home',false)};
document.getElementById('howNav').onclick=e=>{e.preventDefault();go('how',false)};
document.getElementById('whyNav').onclick=e=>{e.preventDefault();go('why',false)};
document.getElementById('resumeNav').onclick=e=>{e.preventDefault();go('resume_advisor',false)};
document.getElementById('loginBtn').onclick=()=>go('login',false);
document.getElementById('demoBtn').onclick=()=>go('interview',true);
document.getElementById('startBtn').onclick=()=>go('interview',true);
</script>
</body></html>
"""


def render_features():
    """Render the dedicated Features page."""
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] > .main { padding: 0 !important; }
        [data-testid="stMainBlockContainer"] { max-width: none !important; padding: 0 !important; }
        [data-testid="stHeader"], [data-testid="stToolbar"], footer { display: none !important; }
        .block-container { padding: 0 !important; max-width: none !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    # Render directly in the Streamlit page instead of nesting the page in an iframe.
    st.html(FEATURES_HTML, unsafe_allow_javascript=True)
