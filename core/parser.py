import fitz  # PyMuPDF
import re

def parse_resume(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        raw_text = ""
        for page in doc:
            raw_text += page.get_text() + "\n" # type: ignore
        
        clean_text = re.sub(r'\s+', ' ', raw_text).strip()
        
        headers = [
            "SKILLS", "SUMMARY", "WORK EXPERIENCE", "EXPERIENCE", 
            "EMPLOYMENT", "PROJECTS", "EDUCATION", "EXTRACURRICULARS", 
            "CERTIFICATIONS", "AWARDS"
        ]
        
        sections = {
            "skills": "",
            "education": "",
            "experience": "",
            "projects": ""
        }
        
        current_section = None
        lines = raw_text.split('\n')
        
        for line in lines:
            cleaned_line = line.strip()
            if not cleaned_line:
                continue
            
            # Check if line is a header
            upper_line = cleaned_line.upper()
            is_header = False
            
            for h in headers:
                if upper_line == h or upper_line == f"**{h}**":
                    is_header = True
                    if h in ["WORK EXPERIENCE", "EXPERIENCE", "EMPLOYMENT"]:
                        current_section = "experience"
                    elif h == "SKILLS":
                        current_section = "skills"
                    elif h == "EDUCATION":
                        current_section = "education"
                    elif h == "PROJECTS":
                        current_section = "projects"
                    else:
                        current_section = "other" 
                    break
            
            if not is_header and current_section and current_section != "other":
                sections[current_section] += cleaned_line + " "
                
        for k in sections:
            sections[k] = re.sub(r'\s+', ' ', sections[k]).strip()
            
        return {
            "raw_text": clean_text,
            "sections": sections
        }
    except Exception as e:
        return {
            "raw_text": "",
            "sections": {"skills": "", "education": "", "experience": ""},
            "error": str(e)
        }
