import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

GOVT_CATEGORIES = ["UPSC Civil Services", "SSC CGL", "Bank PO / Clerk", "NDA / CDS (Defense)", "State PCS", "Government (UPSC/SSC)"]

def generate_interview_questions(job_role, difficulty="Medium", category="Technical"):
    try:
        if category in GOVT_CATEGORIES or job_role in GOVT_CATEGORIES:
            exam_name = category if category in GOVT_CATEGORIES else job_role
            prompt = f"""
            Generate 10 {difficulty} level interview / personality test questions for a candidate appearing for {exam_name}.
            
            Do NOT include any computer science, IT, software engineering, or coding questions.
            
            Include:
            - Policy, Constitution, and Governance Questions
            - General Awareness, Current Affairs, and National Issues
            - Situational Judgement and Administrative Dilemmas
            - Ethics, Integrity, and Decision-making Scenarios
            """
        else:
            prompt = f"""
            Generate 10 {difficulty} level {category} interview questions for a {job_role}.

            Include:
            - {category} specific questions
            - Scenario-based Questions
            """
            
            if category in ["Technical", "Technical / IT", "Coding / System Design"]:
                prompt += "- For Data Structures and Algorithms questions, explicitly provide a relevant LeetCode problem name and its URL (e.g. https://leetcode.com/problems/two-sum/) to practice."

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
        return f"Error: {e}"


def generate_voice_interview_questions(job_role, difficulty="Medium", category="Technical", num_questions=5):
    """Generate structured list of questions for step-by-step Voice Interview Mode."""
    try:
        if category in GOVT_CATEGORIES or job_role in GOVT_CATEGORIES:
            exam_name = category if category in GOVT_CATEGORIES else job_role
            context = f"Government exam personality test / board interview for {exam_name} (Policy, Governance, Current Affairs, Ethics, Situational Judgement — NO IT/coding questions)"
        else:
            context = f"{category} interview for a {job_role} role"

        prompt = f"""Generate exactly {num_questions} {difficulty}-level interview questions for: {context}.
Return ONLY a valid JSON array of strings, no extra text.
Example: ["Question 1...", "Question 2..."]
"""
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500
        )
        content = response.choices[0].message.content.strip()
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
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=900
        )
        content = response.choices[0].message.content.strip()
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            result["score"] = max(0, min(10, int(result.get("score", 5))))
            return result
        return {"score": 5, "strengths": [], "weaknesses": ["Could not parse evaluation."], "ideal_answer": "", "tips": ""}
    except Exception as e:
        return {"score": 0, "strengths": [], "weaknesses": [str(e)], "ideal_answer": "", "tips": ""}