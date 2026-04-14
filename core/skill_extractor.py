import json

def extract_skills(text, skills_file_path="data/skills.json"):
    try:
        with open(skills_file_path, 'r') as f:
            skills_db = json.load(f)
            
        found_skills = set()
        lower_text = text.lower()
        
        for _, skills in skills_db.items():
            for skill in skills:
                if skill.lower() in lower_text:
                    found_skills.add(skill)
                    
        return {
            "skills": list(found_skills)
        }
    except Exception as e:
        return {"skills": [], "error": str(e)}
