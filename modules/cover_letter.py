from modules.groq_client import chat_completion


def generate_cover_letter(name, job_role, skills):

    prompt = f"""
    Write a highly unique, engaging, and professional cover letter.
    Do not use generic, robotic templates. Make it sound passionate, modern, and stand out to top recruiters.

    Candidate Name: {name}
    Applying For: {job_role}
    Skills: {', '.join(skills)}

    Keep it professional, concise (under 350 words), and highlight how the candidate's skills make them an exceptional fit.
    """

    try:
        return chat_completion([{"role": "user", "content": prompt}], max_tokens=800)
    except Exception as e:
        return f"Error generating cover letter: {e}"