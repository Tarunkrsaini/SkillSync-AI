import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def generate_roadmap(job_role, skills, track="Corporate & Tech"):
    if track == "Government Exams":
        prompt = f"""
        Create a complete exam preparation roadmap for cracking {job_role}.

        Subjects Already Covered:
        {', '.join(skills) if skills else 'Starting from scratch'}

        Do NOT include IT, software engineering, or coding topics.
        Include:
        1. Foundation Phase (NCERTs & Static Syllabus)
        2. Core Subject Strategy (Prelims + Mains)
        3. Answer Writing, Speed Practice & Mock Tests
        4. Current Affairs & Revision Schedule
        5. Standard Reference Books
        6. Interview / Personality Test Tips

        Format the response cleanly with headings and bullet points.
        """
    else:
        prompt = f"""
        Create a complete learning roadmap for becoming a professional {job_role}.

        Candidate Skills:
        {', '.join(skills) if skills else 'Beginner'}

        Include:

        1. Beginner Topics
        2. Intermediate Topics
        3. Advanced Topics
        4. Recommended Projects
        5. Free Learning Resources
        6. Interview Preparation Tips

        Format the response with headings and bullet points.
        """

    try:
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating roadmap: {e}"