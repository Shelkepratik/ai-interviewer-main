"""AI-powered resume improvement suggestions for a target job role."""

import json
import streamlit as st
from groq import Groq

from utils import get_key, read_resume


def analyze_resume(role, resume_text, experience_level="Intermediate"):
    """Compare a resume with a target role and recommend truthful improvements."""
    client = Groq(api_key=get_key("GROQ_API_KEY"))
    schema = {
        "type": "object",
        "properties": {
            "match_percent": {"type": "integer"},
            "improvements": {"type": "array", "items": {"type": "string"}},
            "recommended_technologies": {"type": "array", "items": {"type": "string"}},
            "resume_bullets": {"type": "array", "items": {"type": "string"}},
        },
        "required": [
            "match_percent", "improvements",
            "recommended_technologies", "resume_bullets"
        ],
        "additionalProperties": False,
    }
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a practical resume coach. Compare the supplied resume with "
                    "the target job role at the requested experience level. Calibrate "
                    "expectations, skills, projects and wording to that level. "
                    "For GenAI roles, consider Python, LLMs, prompt engineering, embeddings, "
                    "RAG, vector databases, evaluation, agents, LangChain/LangGraph and deployment "
                    "as appropriate to the selected level. "
                    "Recommend relevant skills and technologies that "
                    "are commonly expected for that role, clearly as learning suggestions "
                    "when not evidenced in the resume. Never invent experience, employers, "
                    "certifications, metrics, or achievements. Suggest 3 to 5 improvements, "
                    "5 to 8 relevant technologies/skills, and 2 to 4 truthful editable bullet "
                    "templates based only on evidence in the resume. Return concise JSON."
                ),
            },
            {
                "role": "user",
                "content": f"Target job role: {role}\nExperience level: {experience_level}\nResume text: {resume_text[:6000]}",
            },
        ],
        temperature=0.2,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "resume_role_review",
                "strict": True,
                "schema": schema,
            },
        },
    )
    result = json.loads(response.choices[0].message.content)
    result["match_percent"] = max(0, min(100, int(result["match_percent"])))
    return result


def render_standalone_resume_advisor():
    """Render the Resume Advisor as a separate, directly navigable page."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
        html, body, [class*="st-"] { font-family: Manrope, Arial, sans-serif; }
        [data-testid="stAppViewContainer"] { background: linear-gradient(180deg,#f5f9ff,#fff 45%); }
        [data-testid="stMainBlockContainer"] { max-width: 1000px; padding-top: 2rem; }
        </style>
        """, unsafe_allow_html=True
    )
    if st.button("← Back to Home", key="resume_advisor_home"):
        st.query_params["view"] = "home"
        st.rerun()
    st.title("AI Resume Advisor")
    st.write("Upload your resume and select a target job role to identify skill gaps and improve your resume.")

    role_default = st.session_state.get("role", st.session_state.get("advisor_role", ""))
    existing_resume = st.session_state.get("resume_text") or st.session_state.get("advisor_resume_text")
    if existing_resume:
        st.success("A resume is already available from your interview session. Upload another PDF only if you want to replace it.")
    with st.form("standalone_resume_advisor_form"):
        role_tracks = ["GenAI Engineer", "GenAI Developer", "LLM Engineer", "RAG Engineer", "AI Agent Developer", "Machine Learning Engineer", "Python Developer", "Custom role"]
        selected_track = st.selectbox("Target role", role_tracks, index=0)
        role = st.text_input("Enter custom job role", value=role_default if selected_track == "Custom role" else selected_track, placeholder="e.g. GenAI Engineer") if selected_track == "Custom role" else selected_track
        experience_level = st.selectbox("Experience level", ["Beginner / Fresher", "Junior (0–2 years)", "Intermediate (2–5 years)", "Senior (5–8 years)", "Lead / Architect (8+ years)"], index=0)
        uploaded = st.file_uploader("Upload or replace your resume (PDF)", type=["pdf"], key="advisor_pdf_upload")
        submitted = st.form_submit_button("Analyze My Resume", type="primary")

    if submitted:
        if not role.strip():
            st.error("Please enter your target job role.")
        elif uploaded is None and not existing_resume:
            st.error("Please upload your resume in PDF format.")
        else:
            try:
                resume_text = read_resume(uploaded) if uploaded is not None else existing_resume
                st.session_state.advisor_role = role.strip()
                st.session_state.advisor_resume_text = resume_text
                with st.spinner("Analyzing your resume against the target role..."):
                    st.session_state.standalone_resume_advice = analyze_resume(role.strip(), resume_text, experience_level)
                st.session_state.advisor_experience_level = experience_level
            except Exception as error:
                st.error(str(error))

    advice = st.session_state.get("standalone_resume_advice")
    if advice:
        st.divider()
        st.subheader("Resume match")
        st.caption("Target level: " + st.session_state.get("advisor_experience_level", "Beginner / Fresher"))
        st.metric("Estimated role match", f"{advice['match_percent']}%")
        left, right = st.columns(2)
        with left:
            st.subheader("What to improve")
            for item in advice["improvements"]:
                st.markdown(f"- {item}")
        with right:
            st.subheader("Recommended skills and technologies")
            for item in advice["recommended_technologies"]:
                st.markdown(f"- {item}")
        st.subheader("Suggested resume bullet points")
        for item in advice["resume_bullets"]:
            st.markdown(f"- {item}")
        st.info("Only include skills and achievements you genuinely have. Treat unfamiliar technologies as learning suggestions.")

    st.divider()
    if st.button("Return to Interview Dashboard"):
        st.query_params["view"] = "interview"
        st.rerun()
    st.caption("AI Interviewer · Practice smarter. Interview better. Grow faster.")
