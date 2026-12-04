import os
from groq import Groq
from dotenv import load_dotenv
import json
import re

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

TECH_QUIZ_TOPICS = {
    "Python": ["Variables & Data Types", "Functions & Lambdas", "OOP", "Libraries", "File Handling"],
    "DSA": ["Arrays", "Linked Lists", "Trees", "Graphs", "Sorting & Searching", "Dynamic Programming"],
    "OS": ["Process Management", "Memory Management", "File Systems", "Scheduling", "Deadlocks"],
    "DBMS": ["Normalization", "SQL Queries", "Transactions", "Indexing", "ER Diagrams"],
    "Computer Networks": ["OSI Model", "TCP/IP", "HTTP/HTTPS", "DNS", "Routing"],
    "System Design": ["Load Balancing", "Caching", "Databases", "Microservices", "CAP Theorem"],
}

GOVT_QUIZ_TOPICS = {
    "UPSC Civil Services": ["Polity & Constitution", "History & Culture", "Geography", "Economics", "General Science", "Current Affairs", "Ethics"],
    "SSC CGL": ["Quantitative Aptitude", "General Intelligence", "General Awareness", "English"],
    "Bank PO / Clerk": ["Quantitative Aptitude", "Reasoning", "English", "Banking Awareness", "Computer Aptitude"],
    "NDA / CDS (Defense)": ["Mathematics", "Physics & Chemistry", "General Ability", "English", "Current Affairs"],
    "State PCS": ["State History", "General Studies", "Polity", "Aptitude (CSAT)"],
}


def generate_quiz(topic: str, track: str, num_questions: int = 10) -> list:
    """
    Generate MCQ quiz questions for a given topic.
    Returns list of dicts: {question, options, correct_answer, explanation}
    """
    context = "technical interview and competitive coding" if track == "tech" else "government exam preparation (UPSC/SSC/Bank)"

    prompt = f"""You are creating MCQ quiz questions for {context}.
Topic: {topic}

Generate exactly {num_questions} multiple choice questions. Each must have 4 options (A, B, C, D).

Return ONLY valid JSON array, no extra text:
[
  {{
    "question": "...",
    "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}},
    "correct_answer": "A",
    "explanation": "Brief explanation of why this is correct"
  }}
]
"""
    try:
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=3000
        )
        content = response.choices[0].message.content.strip()
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            questions = json.loads(json_match.group())
            return questions[:num_questions]
        return []
    except Exception as e:
        return [{"question": f"Error: {e}", "options": {"A": "N/A", "B": "N/A", "C": "N/A", "D": "N/A"}, "correct_answer": "A", "explanation": ""}]


def calculate_quiz_score(questions: list, user_answers: dict) -> dict:
    """
    Calculate quiz score.
    user_answers: {question_index: "A"/"B"/"C"/"D"}
    Returns: {score, total, percentage, correct_indices, wrong_indices}
    """
    correct = []
    wrong = []
    for i, q in enumerate(questions):
        user_ans = user_answers.get(i, "")
        if user_ans == q.get("correct_answer", ""):
            correct.append(i)
        else:
            wrong.append(i)

    total = len(questions)
    score = len(correct)
    pct = int((score / max(1, total)) * 100)

    if pct >= 80:
        grade = "🏆 Excellent"
    elif pct >= 65:
        grade = "✅ Good"
    elif pct >= 50:
        grade = "⚠️ Average"
    else:
        grade = "❌ Needs Revision"

    return {
        "score": score,
        "total": total,
        "percentage": pct,
        "grade": grade,
        "correct_indices": correct,
        "wrong_indices": wrong,
    }
