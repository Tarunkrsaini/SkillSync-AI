import os
from groq import Groq
from dotenv import load_dotenv
import json
import re

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

LANGUAGES = {
    "C": ["Basics & Syntax", "Pointers", "Arrays & Strings", "Functions", "Structures", "File I/O", "Memory Management"],
    "C++": ["OOP Concepts", "STL", "Templates", "Pointers & References", "Inheritance", "Polymorphism", "Exception Handling"],
    "Python": ["Syntax & Basics", "Data Structures", "OOP", "File Handling", "Libraries (NumPy/Pandas)", "Decorators", "Generators"],
    "Java": ["OOP", "Collections Framework", "Exception Handling", "Multithreading", "JDBC", "Spring Basics", "Design Patterns"],
    "JavaScript": ["ES6+ Syntax", "DOM Manipulation", "Async/Await & Promises", "Closures & Scopes", "REST APIs", "Node.js Basics", "React Fundamentals"],
    "SQL": ["SELECT & Filtering", "JOINs", "Aggregations", "Subqueries", "Indexes", "Stored Procedures", "Transactions"],
    "Data Structures": ["Arrays & Linked Lists", "Stacks & Queues", "Trees & BST", "Graphs", "Sorting Algorithms", "Dynamic Programming", "Hashing"],
}

LEVEL_CONFIG = {
    "Easy":     {"desc": "Basic syntax, concepts, and simple programs", "pass_score": 60},
    "Medium":   {"desc": "Intermediate problems, logic, and application", "pass_score": 65},
    "Advanced": {"desc": "Complex problems, optimization, and company-level", "pass_score": 70},
}


def generate_language_questions(language: str, level: str, num_questions: int = 5) -> list:
    """
    Generate language-specific questions for a given level.
    Returns a list of question dicts: {question, type, topic}
    """
    prompt = f"""You are a senior software engineer conducting a technical screening for a top tech company.
Generate exactly {num_questions} {level}-level questions to test a candidate's knowledge of {language}.

Level description: {LEVEL_CONFIG[level]['desc']}

Question types to include (mix them):
- Conceptual (theory/definitions)
- Output-based (what will this code print?)
- Write code (small coding task)
- Debug (find the error)

Return ONLY a valid JSON array. No extra text. Format:
[
  {{
    "question": "...",
    "type": "conceptual|output|code|debug",
    "topic": "...",
    "difficulty": "{level}"
  }}
]
"""
    try:
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000
        )
        content = response.choices[0].message.content.strip()
        # Extract JSON from response
        json_match = re.search(r'\[.*\]', content, re.DOTALL)
        if json_match:
            questions = json.loads(json_match.group())
            return questions[:num_questions]
        return []
    except Exception as e:
        return [{"question": f"Error generating questions: {e}", "type": "conceptual", "topic": "Error", "difficulty": level}]


def evaluate_answer(language: str, level: str, question: str, user_answer: str) -> dict:
    """
    Evaluate user's answer to a language question.
    Returns: {score, strengths, weaknesses, ideal_answer, tips}
    """
    if not user_answer or user_answer.strip() == "":
        return {
            "score": 0,
            "strengths": [],
            "weaknesses": ["No answer provided"],
            "ideal_answer": "Please attempt the question.",
            "tips": "Try to always write something, even if unsure."
        }

    prompt = f"""You are evaluating a student's answer to a {language} technical interview question.

Question: {question}
Student's Answer: {user_answer}
Level: {level}

Evaluate strictly but fairly. Return ONLY valid JSON:
{{
  "score": <integer 0-10>,
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "ideal_answer": "...",
  "tips": "..."
}}
"""
    try:
        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        content = response.choices[0].message.content.strip()
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            result["score"] = max(0, min(10, int(result.get("score", 5))))
            return result
        return {"score": 5, "strengths": [], "weaknesses": ["Could not evaluate"], "ideal_answer": "", "tips": ""}
    except Exception as e:
        return {"score": 0, "strengths": [], "weaknesses": [str(e)], "ideal_answer": "", "tips": ""}


def generate_readiness_report(language: str, scores: dict) -> dict:
    """
    Generate a final company-readiness report based on all level scores.
    scores = {"Easy": avg_score, "Medium": avg_score, "Advanced": avg_score}
    Returns: {overall_pct, verdict, weak_areas, recommendation, certificate_earned}
    """
    easy_pct = (scores.get("Easy", 0) / 10) * 100
    medium_pct = (scores.get("Medium", 0) / 10) * 100
    advanced_pct = (scores.get("Advanced", 0) / 10) * 100

    # Weighted: Easy 20%, Medium 35%, Advanced 45%
    overall = int(easy_pct * 0.20 + medium_pct * 0.35 + advanced_pct * 0.45)
    certificate_earned = overall >= 70

    if overall >= 85:
        verdict = "🏆 Excellent! Company Ready"
        verdict_class = "success"
    elif overall >= 70:
        verdict = "✅ Good! Interview Ready"
        verdict_class = "good"
    elif overall >= 55:
        verdict = "⚠️ Almost There! Needs Practice"
        verdict_class = "warning"
    else:
        verdict = "❌ Keep Practicing. Not Ready Yet"
        verdict_class = "danger"

    weak_areas = []
    if easy_pct < 60:
        weak_areas.append("Basic Concepts")
    if medium_pct < 65:
        weak_areas.append("Intermediate Problems")
    if advanced_pct < 70:
        weak_areas.append("Advanced / Company-Level Questions")

    return {
        "overall_pct": overall,
        "easy_pct": int(easy_pct),
        "medium_pct": int(medium_pct),
        "advanced_pct": int(advanced_pct),
        "verdict": verdict,
        "verdict_class": verdict_class,
        "weak_areas": weak_areas,
        "certificate_earned": certificate_earned,
        "language": language
    }
