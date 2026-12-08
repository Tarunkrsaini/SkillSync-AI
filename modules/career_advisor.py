from modules.groq_client import chat_completion


def get_career_advice(skills, job_role, missing_skills):

    prompt = f"""
    The user wants to become a {job_role}.

    Current skills:
    {skills}

    Missing skills:
    {missing_skills}

    Give:
    1. Career advice
    2. Learning roadmap
    3. Recommended projects
    4. Interview preparation tips

    Keep the response simple, concise, and student-friendly.
    """

    try:
        return chat_completion([{"role": "user", "content": prompt}], max_tokens=850)
    except Exception as e:
        return f"Error connecting to AI: {e}"

def chat_with_coach(messages):
    """
    Passes a list of messages (history) to Groq API.
    Messages should be in format [{"role": "user/assistant", "content": "..."}]
    """
    try:
        return chat_completion(messages, max_tokens=850, temperature=0.7)
    except Exception as e:
        return f"Error connecting to AI: {e}"