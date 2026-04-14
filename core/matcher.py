def match_jobs(resume_skills, jobs_data):
    matches = []
    
    resume_skills_lower = [s.lower() for s in resume_skills]
    
    for job in jobs_data:
        job_skills = job.get("skills", [])
        if not job_skills:
            continue
            
        job_skills_lower = [s.lower() for s in job_skills]
        
        overlap = set(resume_skills_lower).intersection(set(job_skills_lower))
        
        score = (len(overlap) / len(job_skills)) * 100
        
        matches.append({
            "title": job.get("title", "Unknown Job"),
            "score": round(score, 2)
        })
        
    matches = sorted(matches, key=lambda x: x["score"], reverse=True)
    return matches
