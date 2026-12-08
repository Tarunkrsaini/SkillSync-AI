from modules.groq_client import chat_completion

def analyze_resume(resume_text):

    prompt = f"""
    Analyze the following resume concisely.

    Resume:

    {resume_text[:3000]}

    Give:
    1. Overall Resume Score (out of 100)
    2. Strengths
    3. Weaknesses
    4. Missing Skills
    5. Resume Formatting Suggestions
    6. ATS Improvement Tips
    7. Final Recommendation

    Use short headings and concise bullet points.
    """

    try:
        return chat_completion([{"role": "user", "content": prompt}], max_tokens=850)
    except Exception as e:
        return f"Error analyzing resume: {e}"