import json
import re
from modules.groq_client import chat_completion

GOVT_CATEGORIES = ["UPSC Civil Services", "SSC CGL", "Bank PO / Clerk", "NDA / CDS (Defense)", "State PCS", "Government (UPSC/SSC)"]

def generate_interview_questions(job_role, difficulty="Medium", category="Technical"):
    try:
        if category in GOVT_CATEGORIES or job_role in GOVT_CATEGORIES:
            exam_name = category if category in GOVT_CATEGORIES else job_role
            prompt = f"""
            Generate 6 simple, clear, {difficulty}-level interview questions for a candidate appearing for {exam_name}.
            Do NOT include computer science, IT, or coding questions.
            Do NOT include answers, expected answers, solutions, or hints — ONLY output the questions.
            Keep each question short (1-2 lines max) and easy to understand, covering Governance, Current Affairs, Situational Judgement, and Ethics.
            Return only a clean numbered list (1 to 6).
            """
        else:
            prompt = f"""
            Generate 6 simple, clear, {difficulty}-level {category} interview questions for a {job_role}.
            Do NOT include answers, expected answers, solutions, or hints — ONLY output the questions.
            Keep each question short (1-2 lines max) and direct.
            """
            if category in ["Technical", "Technical / IT", "Coding / System Design"]:
                prompt += " For DSA questions, optionally mention a relevant LeetCode problem URL."
            prompt += "\nReturn only a clean numbered list (1 to 6)."

        return chat_completion([{"role": "user", "content": prompt}], max_tokens=650)

    except Exception as e:
        return f"Error: {e}"


def generate_voice_interview_questions(job_role, difficulty="Medium", category="Technical", num_questions=5):
    """Generate structured list of simple questions for 1-by-1 Interview Mode."""
    try:
        if category in GOVT_CATEGORIES or job_role in GOVT_CATEGORIES:
            exam_name = category if category in GOVT_CATEGORIES else job_role
            context = f"Government exam personality test for {exam_name} (Governance, Current Affairs, Ethics, Situational Judgement — NO IT/coding questions)"
        else:
            context = f"{category} interview for a {job_role} role"

        prompt = f"""Generate exactly {num_questions} simple, direct, 1-sentence {difficulty}-level interview questions for: {context}.
Keep each question clear and concise.
Do NOT include expected answers, solutions, or hints in any question.
Return ONLY a valid JSON array of strings, no extra text.
Example: ["Question 1?", "Question 2?"]
"""
        content = chat_completion([{"role": "user", "content": prompt}], max_tokens=650).strip()
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            questions = json.loads(json_match.group())
            return [str(q) for q in questions[:num_questions]]
        return [f"Tell me about your preparation and core strengths for {job_role}."]
    except Exception as e:
        return [f"Error generating interview questions: {e}"]


def evaluate_interview_answer(job_role, category, question, user_answer):
    """Evaluate user's interview answer and compare with an ideal model answer."""
    if not user_answer or not user_answer.strip():
        return {
            "score": 0,
            "strengths": [],
            "weaknesses": ["No answer provided."],
            "ideal_answer": "Please type or speak your answer before submitting.",
            "tips": "Structure your answer with a clear point, reasoning, and an example."
        }

    is_govt = category in GOVT_CATEGORIES or job_role in GOVT_CATEGORIES
    role_ctx = category if is_govt else f"{job_role} ({category})"

    prompt = f"""You are a senior interview panelist evaluating a candidate for {role_ctx}.

Question / Context: {question}
Candidate's Answer: {user_answer}

Compare the candidate's answer against an ideal answer. Evaluate strictly, constructively, and concisely.
Return ONLY valid JSON:
{{
  "score": <integer 0-10>,
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "ideal_answer": "A clear, well-structured model answer for comparison",
  "tips": "One actionable tip to improve"
}}
"""
    try:
        content = chat_completion([{"role": "user", "content": prompt}], max_tokens=750).strip()
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            result["score"] = max(0, min(10, int(result.get("score", 5))))
            return result
        return {"score": 5, "strengths": [], "weaknesses": ["Could not parse evaluation."], "ideal_answer": "", "tips": ""}
    except Exception as e:
        return {"score": 0, "strengths": [], "weaknesses": [str(e)], "ideal_answer": "", "tips": ""}