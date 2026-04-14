import streamlit as st
import os
import tempfile
import glob
import datetime
from dotenv import load_dotenv

load_dotenv()

from core.parser import parse_resume
from core.skill_extractor import extract_skills
from core.matcher import match_jobs
from core.gap_analysis import analyze_gaps
from core.scorer import score_resume
from ai.gemini_module import analyze_with_gemini
from utils.json_io import save_json, load_json

st.set_page_config(page_title="Smart Resume Analyzer", layout="wide")

# Ensure output directory exists
os.makedirs("output", exist_ok=True)

def display_results(data, filepath=None):
    parsed_data = data["parsed_data"]
    extracted_skills = data["skills"]
    resume_score = data["score"]
    job_matches = data["matches"]
    jobs_data = load_json("data/jobs.json")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Resume Score")
        st.metric(label="Overall Score", value=f"{resume_score['score']}/100")
        st.write("**Breakdown:**")
        st.write(f"- Skills: {resume_score['breakdown']['skills']}/40")
        st.write(f"- Experience: {resume_score['breakdown']['experience']}/30")
        st.write(f"- Education: {resume_score['breakdown']['education']}/30")
        
        st.subheader("Extracted Skills")
        st.write(", ".join(extracted_skills["skills"]) if extracted_skills["skills"] else "No skills found.")
        
        st.subheader("Extracted Sections")
        with st.expander("View Sections"):
            st.write("**Skills:**", parsed_data["sections"].get("skills", "Not found"))
            st.write("**Experience:**", parsed_data["sections"].get("experience", "Not found"))
            st.write("**Education:**", parsed_data["sections"].get("education", "Not found"))
            
    with col2:
        st.subheader("Top Job Matches")
        if job_matches:
            top_job = job_matches[0]
            st.write(f"**Best Match:** {top_job['title']} ({top_job['score']}%)")
            
            top_job_data = next((j for j in jobs_data if j["title"] == top_job["title"]), None)
            if top_job_data:
                gaps = analyze_gaps(extracted_skills["skills"], top_job_data["skills"])
                st.write("**Matched Skills:**", ", ".join(gaps["matched_skills"]) if gaps["matched_skills"] else "None")
                st.write("**Missing Skills:**", ", ".join(gaps["missing_skills"]) if gaps["missing_skills"] else "None")
            
            st.write("---")
            st.write("**Other Matches:**")
            for match in job_matches[1:5]:
                st.write(f"- {match['title']}: {match['score']}%")
        else:
            st.write("No job matches found.")
            
    st.write("---")
    st.subheader("Gemini AI Insights")
    
    if "ai_insights" in data:
        ai_insights = data["ai_insights"]
        st.write("**Summary:**")
        st.write(ai_insights.get("summary", ""))
        
        st.write("**Suggestions for Improvement:**")
        for sug in ai_insights.get("suggestions", []):
            st.write(f"- {sug}")
            
        st.write("**Job Fit Explanation:**")
        st.write(ai_insights.get("job_fit_explanation", ""))
    else:
        if st.button("Generate AI Insights"):
            with st.spinner("Consulting Gemini..."):
                if job_matches:
                    top_job_data = next((j for j in jobs_data if j["title"] == job_matches[0]["title"]), {"title": "General", "description": "General analysis"})
                else:
                    top_job_data = {"title": "General", "description": "General analysis"}
                    
                ai_insights = analyze_with_gemini(
                    resume_data={"skills": extracted_skills["skills"], "sections": parsed_data["sections"]},
                    job_data=top_job_data
                )
                
                data["ai_insights"] = ai_insights
                if filepath:
                    save_json(data, filepath)
                
                st.rerun()

st.sidebar.title("History")
history_files = sorted(glob.glob("output/analysis_*.json"), reverse=True)

history_options = ["New Analysis"]
for f in history_files:
    basename = os.path.basename(f)
    ts_str = basename.replace("analysis_", "").replace(".json", "")
    try:
        dt = datetime.datetime.strptime(ts_str, "%Y%m%d_%H%M%S")
        readable = dt.strftime("%Y-%m-%d %H:%M:%S")
        history_options.append(f"{readable} ({basename})")
    except:
        history_options.append(basename)

selected_option = st.sidebar.selectbox("View Previous Results", history_options)

if selected_option == "New Analysis":
    st.title("ResuMatch")
    st.write("Upload your resume to get insights, job matches, and AI-powered feedback.")

    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        file_hash = hash(file_bytes)
        
        if st.session_state.get("file_hash") != file_hash:
            with st.spinner("Analyzing resume..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(file_bytes)
                    tmp_path = tmp_file.name
                    
                try:
                    parsed_data = parse_resume(tmp_path)
                    extracted_skills = extract_skills(parsed_data["raw_text"], "data/skills.json")
                    resume_score = score_resume(parsed_data, extracted_skills)
                    jobs_data = load_json("data/jobs.json")
                    job_matches = match_jobs(extracted_skills["skills"], jobs_data)
                    
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    filepath = f"output/analysis_{timestamp}.json"
                    
                    analysis_data = {
                        "filename": uploaded_file.name,
                        "parsed_data": parsed_data,
                        "skills": extracted_skills,
                        "score": resume_score,
                        "matches": job_matches
                    }
                    
                    save_json(analysis_data, filepath)
                    
                    st.session_state.file_hash = file_hash
                    st.session_state.analysis_data = analysis_data
                    st.session_state.filepath = filepath
                            
                finally:
                    os.unlink(tmp_path)
        
        st.success("Analysis complete!")
        display_results(st.session_state.analysis_data, st.session_state.filepath)
else:
    if selected_option and "(" in selected_option:
        filename = selected_option.split("(")[-1].replace(")", "")
        filepath = os.path.join("output", filename)
    else:
        filepath = os.path.join("output", selected_option or "")
        
    if os.path.exists(filepath):
        data = load_json(filepath)
        st.title(f"History: {data.get('filename', 'Resume')}")
        display_results(data, filepath)
    else:
        st.error("File not found.")
