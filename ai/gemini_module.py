import os
import json
from google import genai
from google.genai import types

def analyze_with_gemini(resume_data, job_data):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {
            "summary": "Error: GEMINI_API_KEY not found.",
            "suggestions": [],
            "job_fit_explanation": ""
        }
        
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        You are an expert technical recruiter. Analyze this resume against the job description.
        
        Resume Data:
        {json.dumps(resume_data, indent=2)}
        
        Job Description:
        {json.dumps(job_data, indent=2)}
        
        Provide your analysis in the following JSON format ONLY:
        {{
            "summary": "A brief 2-3 sentence summary of the candidate.",
            "suggestions": ["Suggestion 1", "Suggestion 2", "Suggestion 3"],
            "job_fit_explanation": "A brief explanation of why they are or aren't a good fit."
        }}
        """
        
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )
        
        result = json.loads(response.text)
        return result
    except Exception as e:
        return {
            "summary": f"Error calling Gemini API: {str(e)}",
            "suggestions": [],
            "job_fit_explanation": ""
        }
