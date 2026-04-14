def analyze_gaps(resume_skills, job_skills):
    resume_skills_lower = {s.lower(): s for s in resume_skills}
    job_skills_lower = {s.lower(): s for s in job_skills}
    
    matched = []
    missing = []
    
    for j_lower, j_original in job_skills_lower.items():
        if j_lower in resume_skills_lower:
            matched.append(j_original)
        else:
            missing.append(j_original)
            
    return {
        "matched_skills": matched,
        "missing_skills": missing
    }
