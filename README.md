# 🚀 SkillSync AI — Your Personal AI Career Copilot

SkillSync AI is a modern, glassmorphism-themed, AI-powered career and exam preparation platform built with **Streamlit** and **Groq LLM (`qwen/qwen3.8-27b`)**. It supports two dedicated tracks — **IT & Corporate** and **Government Exams** — with personalized dashboards, interactive testing, voice-enabled mock interviews, skill heat maps, and exportable PDF progress reports.

---

## 🏗️ System Architecture

![SkillSync AI System Architecture](assets/architecture_diagram.jpg)

The application connects the **Streamlit App (`app.py`)** and **Accounts & Tracks (`auth.py`)** to two modular layers:
* **Career Tools**: LeetCode Tracker, Skill Extraction, Skill & Syllabus Gaps, Learning Roadmaps, ATS Matching, Resume Analysis, Cover Letters, Role Recommendations, and AI Career Coach.
* **Learning & Assessment**: Mock Interviews, Track Quizzes, Progress PDF Export, 3-Level Language Mastery Tests, and Readiness & History Tracking.
* **AI & Persistence**: Unified `groq_client.py` (with `.env` + `st.secrets` support and automatic rate-limit model fallback), LeetCode GraphQL API, and SQLite3 (`users.db`).

---

## ✨ Key Features

### 1. 🔐 Authentication, Track Selection & Guest Mode
* **Locked Post-Login Track Selection**: After logging in for the first time, users choose either **IT & Corporate** or **Government Exams** (`user_track` saved in SQLite) to unlock a dedicated track-specific dashboard and navigation menu.
* **Guest Preview Mode**: Explore both **IT & Corporate** and **Government Exams** dashboards, quizzes, and tools without registering.
* **Account Management**: Profile links (LinkedIn, GitHub, Portfolio), custom profile avatar upload, and encrypted (SHA-256) local password updates.

### 2. 🧪 Language Mastery Test (3-Level Company Readiness — IT Track)
* **7 Programming Tracks**: `C`, `C++`, `Python`, `Java`, `JavaScript`, `SQL`, and `Data Structures`.
* **Progressive 3-Level Testing**: Test yourself across **Easy**, **Medium**, and **Advanced** rounds (conceptual, output prediction, coding, and debugging questions).
* **AI Answer Comparison (Type or Speak)**: Submit answers via typing or voice input (`SpeechRecognition`) and get an AI score (`0–10`), strengths, weaknesses, tips, and an **Ideal Answer** comparison.
* **Company Readiness & Certificate**: Weighted 3-level readiness verdict and downloadable **Certificate of Completion** when earning `70%+`.

### 3. 📝 Track-Aware AI MCQ Quiz System
* **Technical Track**: Python, DSA, Operating Systems, DBMS, Computer Networks, and System Design.
* **Government Track**: UPSC Civil Services, SSC CGL, Bank PO / Clerk, NDA / CDS (Defense), and State PCS.
* **Instant Grading & Explanations**: Generates 5–10 concise MCQs per session with answer review, explanations, quiz history tracking, and **Peer Benchmarking**.

### 4. 📊 AI Readiness Score, Skill Heat Map & Peer Benchmark
* **AI Readiness Gauge (`0–100%`)**: Calculated dynamically from Language Mastery scores, Quiz performance, and topic breadth.
* **Skill & Subject Heat Map**: Color-coded dashboard tiles showing strong, moderate, weak, and pending topics/subjects at a glance.
* **Peer Benchmark**: Compares your quiz and language test scores against other attempts in the local benchmark pool.

### 5. 🎤 AI Mock Interview & Answer Comparison
* **Two Modes**:
  * **🎙️ 1-by-1 Interactive Interview**: Step through clear, focused interview questions one at a time, speak or type your response, and receive AI scoring (`0–10`), strengths, weaknesses, and an **Ideal Model Answer** comparison.
  * **📋 Simple Question Sheet**: Generate 6 concise role/exam-specific questions (with LeetCode practice links for Tech/DSA, and Governance/Ethics/Current Affairs for Govt Exams) plus AI answer evaluation.
* **On-Demand Voice Control**: AI Text-to-Speech (`SpeechSynthesis`) speaks only when you click **Speak Question** or **Speak AI Feedback**, and Voice Input (`webkitSpeechRecognition`) transcribes your spoken answers directly into the response box.

### 6. 🎓 Job & Exam Matched Recommendations
* Click any target Tech role (**Data Scientist**, **AI/ML Engineer**, **Software Engineer**, **Full Stack Developer**, **Cloud Engineer**, etc.) or Government exam (**UPSC Civil Services**, **SSC CGL**, **Bank PO / Clerk**, **NDA / CDS**, **State PCS**) to browse curated **Courses**, **Certifications**, **Hands-on Projects**, and **Standard Reference Books**.

### 7. 📄 Resume Suite, AI Coach, Roadmaps & PDF Export
* **Resume Analyzer & ATS Score**: Upload PDF resumes (`PyPDF2`), extract skills, inspect keyword gaps, and check Job Description match scores.
* **Resume Builder**: Export print-ready HTML resumes in 3 layouts (*Minimalist Blue*, *Modern Slate*, *Elegant Emerald*).
* **AI Career Coach & Personalized Roadmap**: Groq-powered career chat (with optional TTS/STT) and AI-generated track-specific learning/exam roadmaps.
* **Cover Letter Generator**: Tailored AI cover letters downloadable directly from the editor.
* **PDF Progress Report Export**: Download a formatted PDF summary (`reportlab`) of your AI Readiness Score, skills/syllabus coverage, quiz history, and language test progress.
* **Dark & Light Mode**: Switch seamlessly between Dark Mode and Light Mode in Settings.

---

## 🛠️ Technology Stack
* **Frontend & App Framework**: Streamlit + Custom CSS (`assets/style.css`)
* **AI / LLM Engine**: Groq Cloud API (`qwen/qwen3.8-27b` primary, with automatic `openai/gpt-oss-20b` / `openai/gpt-oss-120b` rate-limit fallback via `modules/groq_client.py`)
* **Database**: SQLite3 (`database/users.db`)
* **PDF Parsing & Export**: `PyPDF2` (resume extraction) & `reportlab` (PDF progress reports)
* **External Integrations**: LeetCode Public GraphQL API
* **Voice I/O**: Browser HTML5 Web Speech API (`SpeechSynthesis` & `webkitSpeechRecognition`)

---

## 📦 Local Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/Tarunkrsaini/SkillSync-AI.git
   cd SkillSync-AI
   ```

2. **Create & Activate Virtual Environment**:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   Create a `.env` file in the project root (refer to `.env.example`):
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

5. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

---

## ☁️ Deploying on Streamlit Community Cloud

1. Push this repository to GitHub (`main` branch).
2. Open **[share.streamlit.io](https://share.streamlit.io)** and create a new app pointing to `Tarunkrsaini/SkillSync-AI` → `main` → `app.py`.
3. Under **Advanced settings → Secrets** (or **Manage app → Settings → Secrets**), add:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
4. Click **Deploy** — `modules/groq_client.py` automatically reads `st.secrets["GROQ_API_KEY"]` on cloud deployments.

---

## 📂 Project Structure
```text
SkillSync-AI/
├── app.py                         # Main Streamlit UI, routing & page renderers
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variable template
├── assets/
│   ├── architecture_diagram.jpg   # System architecture overview diagram
│   ├── style.css                  # Glassmorphism & theme styling
│   └── ...                        # Dashboard & login visual assets
├── database/
│   └── users.db                   # Auto-initialized SQLite database
└── modules/
    ├── ats_score.py               # ATS skill match scoring
    ├── auth.py                    # User registration, login, track & password updates
    ├── career_advisor.py          # Groq AI Career Coach chat
    ├── cover_letter.py            # AI cover letter generator
    ├── database.py                # SQLite schema initialization
    ├── groq_client.py             # Lazy Groq client, st.secrets loader & OTPM fallback
    ├── language_test.py           # 3-level programming language test & readiness report
    ├── leetcode.py                # LeetCode GraphQL stats fetcher
    ├── mock_interview.py          # Mock interview, voice interview & answer evaluation
    ├── pdf_export.py              # ReportLab PDF progress report generator
    ├── performance_tracker.py     # Readiness score, peer benchmark & test/quiz history
    ├── quiz_generator.py          # Tech & Govt MCQ quiz generator & scorer
    ├── recommendations.py         # Curated courses, certifications, projects & books
    ├── resume_feedback.py         # AI resume critique
    ├── resume_parser.py           # PDF text extraction
    ├── roadmap_generator.py       # AI roadmap generator (IT & Govt tracks)
    ├── skill_extractor.py         # Resume skill extraction
    └── skill_gap.py               # Job skill & Govt syllabus gap analysis
```

---

## 🔮 Future Scope
* **Live Code Execution Sandbox**: Run and test `C`, `C++`, `Python`, and `Java` solutions against automated test cases directly inside the Language Mastery Test.
* **Cloud Database & OAuth**: Migrate local SQLite persistence to cloud PostgreSQL with Google/GitHub OAuth login for multi-device sync across Streamlit Cloud deployments.
* **Adaptive Revision Reminders**: Smart topic prioritization based on weak heat-map tiles and past quiz performance.

---

## 🤝 Contributing
Contributions, issues, and feature requests are welcome!
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/amazing-feature`).
3. Commit your changes (`git commit -m "feat: Add amazing feature"`).
4. Push to the branch (`git push origin feature/amazing-feature`) and open a Pull Request.

---

## 👨‍💻 Author & Support
* **Developer**: [Tarun Kumar Saini](https://github.com/Tarunkrsaini)
* **Repository**: [github.com/Tarunkrsaini/SkillSync-AI](https://github.com/Tarunkrsaini/SkillSync-AI)

If you find **SkillSync AI** helpful, consider giving the repository a ⭐ on GitHub!
