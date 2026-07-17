"""
app.py
------
AI Resume Analyzer - Streamlit application entry point.

Run with:
    streamlit run app.py

This file is intentionally kept "thin" - it only handles UI layout and
orchestration. All heavy lifting (PDF parsing, text stats, TF-IDF scoring,
skill matching, charting) lives in utils.py / analyzer.py / charts.py.
"""

import streamlit as st

from utils import (
    extract_text_from_pdf,
    word_count,
    estimated_reading_time,
    validate_uploaded_pdf,
    validate_inputs,
)
from analyzer import (
    compute_match_score,
    analyze_skills,
    generate_summary,
    generate_suggestions,
)
from charts import match_score_gauge, skills_coverage_chart


# ---------------------------------------------------------------------------
# Page configuration (must be the first Streamlit command)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon=":page_facing_up:",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css(file_path: str) -> None:
    """Inject a local CSS file into the Streamlit app, if it exists."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        # Non-fatal: app still works without custom styling.
        pass


@st.cache_data(show_spinner=False)
def extract_resume_text_cached(file_name: str, file_bytes: bytes) -> str:
    """Extract resume text once per uploaded file content."""
    return extract_text_from_pdf(file_bytes, file_name=file_name)


load_css("style.css")


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## AI Resume Analyzer")
    st.markdown(
        "Upload your resume (PDF) and paste a job description to get an "
        "instant **ATS match score**, **skills gap analysis**, and "
        "**improvement suggestions**."
    )
    st.markdown("---")
    st.markdown("### How it works")
    st.markdown(
        "1. Upload your resume as a **PDF**.\n"
        "2. Paste the **job description** text.\n"
        "3. Click **Analyze Resume**.\n"
        "4. Review your score, skills, and suggestions."
    )
    st.markdown("---")
    st.markdown("### About the scoring")
    st.caption(
        "The match score uses **TF-IDF** vectorization and **Cosine "
        "Similarity** to measure how closely your resume's language "
        "aligns with the job description. Skills are matched against a "
        "curated keyword dictionary covering programming, data/ML, cloud, "
        "databases, web frameworks, and soft skills."
    )
    st.markdown("---")
    st.caption("Built with Streamlit, pdfplumber, pure-Python scoring & Plotly.")


# ---------------------------------------------------------------------------
# Main layout
# ---------------------------------------------------------------------------
st.title("AI Resume Analyzer")
st.markdown(
    "Analyze how well your resume matches a job description and get "
    "actionable, ATS-friendly improvement tips."
)

col_upload, col_jd = st.columns(2)
resume_text = ""

with col_upload:
    st.subheader("1. Upload Resume (PDF)")
    uploaded_file = st.file_uploader(
        "Choose a PDF file", type=["pdf"], help="Only PDF resumes are supported."
    )
    upload_error = validate_uploaded_pdf(uploaded_file) if uploaded_file is not None else ""
    if uploaded_file is not None and upload_error:
        st.error(upload_error)
    elif uploaded_file is not None:
        upload_size_kb = uploaded_file.size / 1024
        st.success(f"Ready: {uploaded_file.name} ({upload_size_kb:.1f} KB)")
        st.caption("Upload received. Reading PDF text now...")
        try:
            resume_text = extract_resume_text_cached(
                uploaded_file.name,
                uploaded_file.getvalue(),
            )
        except ValueError as e:
            st.error(str(e))
        else:
            st.caption(f"Extracted {word_count(resume_text)} words from the uploaded resume.")
            with st.expander("Preview extracted text"):
                st.text(resume_text[:2500])

with col_jd:
    st.subheader("2. Paste Job Description")
    jd_text_input = st.text_area(
        "Job description",
        height=220,
        placeholder="Paste the full job description here...",
        label_visibility="collapsed",
    )

analyze_clicked = st.button("Analyze Resume", type="primary", use_container_width=False)

st.markdown("---")

# ---------------------------------------------------------------------------
# Analysis workflow
# ---------------------------------------------------------------------------
if analyze_clicked:
    # --- Step 1: Basic guard clauses / error handling ---
    upload_error = validate_uploaded_pdf(uploaded_file)
    if upload_error:
        st.error(upload_error)
        st.stop()

    if not jd_text_input or not jd_text_input.strip():
        st.error("Please paste a job description before analyzing.")
        st.stop()

    if not resume_text:
        st.error("Could not extract readable text from the uploaded resume.")
        st.stop()

    # --- Step 3: Validate inputs ---
    validation_error = validate_inputs(resume_text, jd_text_input)
    if validation_error:
        st.error(validation_error)
        st.stop()

    # --- Step 4: Run the analysis ---
    with st.spinner("Analyzing resume against job description..."):
        try:
            match_score = compute_match_score(resume_text, jd_text_input)
            matched_skills, missing_skills, resume_only_skills = analyze_skills(
                resume_text, jd_text_input
            )
            summary = generate_summary(resume_text)
            wc = word_count(resume_text)
            reading_time = estimated_reading_time(wc)
            suggestions = generate_suggestions(match_score, missing_skills, wc)
        except Exception as e:
            st.error(f"Something went wrong during analysis: {e}")
            st.stop()

    st.success("Analysis complete!")

    # --- Step 5: Top-level metrics row ---
    st.subheader("Overview")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("ATS Match Score", f"{match_score}%")
    m2.metric("Word Count", f"{wc}")
    m3.metric("Est. Reading Time", f"{reading_time} min")
    m4.metric(
        "Skills Matched",
        f"{len(matched_skills)} / {len(matched_skills) + len(missing_skills)}",
    )

    # --- Step 6: Charts ---
    st.markdown("### Visual Breakdown")
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.plotly_chart(match_score_gauge(match_score), use_container_width=True)
    with chart_col2:
        st.plotly_chart(
            skills_coverage_chart(len(matched_skills), len(missing_skills)),
            use_container_width=True,
        )

    # --- Step 7: Skills breakdown ---
    st.markdown("### Skills Analysis")
    skill_col1, skill_col2 = st.columns(2)
    with skill_col1:
        st.markdown("**Skills Found (matched with JD)**")
        if matched_skills:
            st.markdown(" ".join(f"`{s}`" for s in sorted(matched_skills)))
        else:
            st.info("No direct skill matches found.")

    with skill_col2:
        st.markdown("**Missing Skills (in JD, not in resume)**")
        if missing_skills:
            st.markdown(" ".join(f"`{s}`" for s in sorted(missing_skills)))
        else:
            st.success("No missing skills detected - great coverage!")

    if resume_only_skills:
        with st.expander("Additional skills found in your resume (not required by this JD)"):
            st.markdown(" ".join(f"`{s}`" for s in sorted(resume_only_skills)))

    # --- Step 8: Resume summary ---
    st.markdown("### Resume Summary")
    st.write(summary)

    # --- Step 9: Improvement suggestions ---
    st.markdown("### Improvement Suggestions")
    for tip in suggestions:
        st.markdown(f"- {tip}")

    # --- Step 10: Raw extracted text (optional, for transparency/debugging) ---
    with st.expander("View extracted resume text"):
        st.text(resume_text)

else:
    st.info(
        "Upload a resume and paste a job description, then click "
        "**Analyze Resume** to begin."
    )
