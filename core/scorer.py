def score_resume(parsed_data, extracted_skills):
    score = 0
    breakdown = {
        "skills": 0,
        "experience": 0,
        "education": 0
    }
    
    skills_count = len(extracted_skills.get("skills", []))
    skills_score = min(40, skills_count * 4)
    breakdown["skills"] = skills_score
    score += skills_score
    
    exp_text = parsed_data.get("sections", {}).get("experience", "")
    if len(exp_text) > 50:  
        breakdown["experience"] = 30
        score += 30
        
    edu_text = parsed_data.get("sections", {}).get("education", "")
    if len(edu_text) > 20:
        breakdown["education"] = 30
        score += 30
        
    return {
        "score": score,
        "breakdown": breakdown
    }
