import streamlit as st
import os
import pandas as pd
import base64
from modules.auth import login_user, register_user, save_user_track, get_user_track, update_user_password
from modules.skill_gap import JOB_SKILLS, GOVT_EXAMS, get_skill_gap
from modules.ats_score import calculate_ats_score
from modules.resume_parser import extract_text_from_pdf
from modules.skill_extractor import extract_skills
from modules.career_advisor import chat_with_coach
from modules.mock_interview import generate_interview_questions, generate_voice_interview_questions, evaluate_interview_answer
from modules.cover_letter import generate_cover_letter
from modules.roadmap_generator import generate_roadmap
from modules.leetcode import get_leetcode_stats
from modules.language_test import LANGUAGES, LEVEL_CONFIG, generate_language_questions, evaluate_answer as evaluate_lang_answer, generate_readiness_report
from modules.quiz_generator import TECH_QUIZ_TOPICS, GOVT_QUIZ_TOPICS, generate_quiz, calculate_quiz_score
from modules.performance_tracker import save_language_score, get_language_progress, save_quiz_score, get_quiz_history, get_peer_benchmark, get_readiness_score, init_performance_tables
from modules.recommendations import get_recommendations, get_all_roles
from modules.pdf_export import generate_progress_pdf
import streamlit.components.v1 as components
import logging
logging.getLogger("streamlit.deprecation_util").setLevel(logging.ERROR)
logging.getLogger("streamlit.elements.iframe").setLevel(logging.ERROR)

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="SkillSync AI - Your Personal Career Copilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# IMAGE BASE64 HELPER
# ==========================================
def get_base64_image(image_path):
    try:
        if os.path.exists(image_path):
            with open(image_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode()
                return f"data:image/jpeg;base64,{encoded_string}"
    except Exception:
        pass
    return ""

# ==========================================
# STYLE SHEET INJECTION
# ==========================================
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("assets/style.css")

# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "guest_mode" not in st.session_state:
    st.session_state.guest_mode = False
if "user_data" not in st.session_state:
    st.session_state.user_data = None
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "career_track" not in st.session_state:
    st.session_state.career_track = "Corporate & Tech"
if "user_track_selected" not in st.session_state:
    st.session_state.user_track_selected = False
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "skills" not in st.session_state:
    st.session_state.skills = []
if "job_role" not in st.session_state:
    st.session_state.job_role = "Data Scientist"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "activities" not in st.session_state:
    st.session_state.activities = {
        "resume": "Not uploaded yet",
        "interview": "No attempts",
        "roadmap": "Not generated",
        "cover_letter": "Not generated",
        "skill_gap": "Not analyzed"
    }
# Language test session states
if "lang_test_language" not in st.session_state:
    st.session_state.lang_test_language = None
if "lang_test_level" not in st.session_state:
    st.session_state.lang_test_level = None
if "lang_test_questions" not in st.session_state:
    st.session_state.lang_test_questions = []
if "lang_test_current_q" not in st.session_state:
    st.session_state.lang_test_current_q = 0
if "lang_test_scores" not in st.session_state:
    st.session_state.lang_test_scores = {}
if "lang_test_answers" not in st.session_state:
    st.session_state.lang_test_answers = []
if "lang_test_feedback" not in st.session_state:
    st.session_state.lang_test_feedback = []
# Quiz session states
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []
if "quiz_user_answers" not in st.session_state:
    st.session_state.quiz_user_answers = {}
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "quiz_saved" not in st.session_state:
    st.session_state.quiz_saved = False
if "quiz_topic" not in st.session_state:
    st.session_state.quiz_topic = None
if "lang_test_saved" not in st.session_state:
    st.session_state.lang_test_saved = False
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "studied_subjects" not in st.session_state:
    st.session_state.studied_subjects = []
if "voice_interview_questions" not in st.session_state:
    st.session_state.voice_interview_questions = []
if "voice_interview_idx" not in st.session_state:
    st.session_state.voice_interview_idx = 0
if "voice_interview_feedback" not in st.session_state:
    st.session_state.voice_interview_feedback = []

# ==========================================
# COMMON COMPONENTS
# ==========================================

def speak_text(text):
    import re
    # Strip markdown headers, bold/italics, bullet characters
    clean_text = re.sub(r'#+\s*', '', text)
    clean_text = re.sub(r'\*+', '', clean_text)
    clean_text = re.sub(r'_+', '', clean_text)
    clean_text = re.sub(r'^[-\*\+]\s+', '', clean_text, flags=re.MULTILINE)
    clean_text = clean_text.replace('`', '').replace('\n', ' ').replace('\r', ' ')
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    
    # Base64 encode to prevent string quotes and escape sequence errors in javascript
    b64_text = base64.b64encode(clean_text.encode('utf-8')).decode('utf-8')
    
    html_code = f"""
    <script>
        (function() {{
            const speak = () => {{
                try {{
                    window.parent.speechSynthesis.cancel();
                    // Decode base64 safely supporting utf-8 characters
                    const cleanText = decodeURIComponent(escape(window.atob("{b64_text}")));
                    const msg = new SpeechSynthesisUtterance(cleanText);
                    
                    let voices = window.parent.speechSynthesis.getVoices();
                    let femaleVoice = voices.find(v => 
                        v.name.toLowerCase().includes("female") || 
                        v.name.toLowerCase().includes("zira") || 
                        v.name.toLowerCase().includes("google us english") ||
                        v.name.toLowerCase().includes("samantha") ||
                        v.lang.includes("en-US")
                    );
                    
                    if (femaleVoice) {{
                        msg.voice = femaleVoice;
                    }}
                    msg.rate = 1.0;
                    window.parent.speechSynthesis.speak(msg);
                }} catch(err) {{
                    console.error("Speech Synthesis Error:", err);
                }}
            }};
            
            if (window.parent.speechSynthesis.getVoices().length > 0) {{
                speak();
            }} else {{
                window.parent.speechSynthesis.onvoiceschanged = speak;
            }}
        }})();
    </script>
    """
    components.html(html_code, height=0)

def render_voice_input(placeholder_search, key):
    html_code = f"""
    <div style="font-family: sans-serif; display: flex; flex-direction: column; gap: 6px;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <button id="mic_btn" style="background: linear-gradient(135deg, #2563EB, #7C3AED); color: white; border: none; padding: 10px 18px; border-radius: 8px; font-weight: 600; cursor: pointer; display: flex; align-items: center; gap: 8px; font-size: 14px;">
                🎤 Speak Answer
            </button>
            <span id="status" style="font-size: 0.85rem; color: #94A3B8;">Click to speak answer</span>
        </div>
        <div id="transcript_box" style="display:none; font-size:0.82rem; color:#60A5FA; background:rgba(37,99,235,0.08); padding:6px 10px; border-radius:6px; border:1px solid rgba(37,99,235,0.2);"></div>
    </div>
    
    <script>
        const btn = document.getElementById("mic_btn");
        const status = document.getElementById("status");
        const transcriptBox = document.getElementById("transcript_box");
        
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {{
            status.innerText = "Voice input requires Chrome/Edge.";
            btn.disabled = true;
            btn.style.opacity = "0.5";
        }} else {{
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';
            
            btn.onclick = () => {{
                try {{
                    recognition.start();
                    status.innerText = "Listening... Speak now.";
                    btn.style.background = "#EF4444";
                    btn.innerText = "🛑 Recording...";
                }} catch (e) {{
                    status.innerText = "Already listening...";
                }}
            }};
            
            recognition.onresult = (event) => {{
                const text = event.results[0][0].transcript;
                status.innerText = "Transcribed!";
                btn.style.background = "linear-gradient(135deg, #2563EB, #7C3AED)";
                btn.innerText = "🎤 Speak Answer";
                transcriptBox.style.display = "block";
                transcriptBox.innerText = "🗣️ Heard: " + text;
                
                try {{
                    const parentDoc = window.parent.document;
                    const textareas = Array.from(parentDoc.querySelectorAll("textarea"));
                    let target = null;
                    for (let ta of textareas) {{
                        if (ta.placeholder && ta.placeholder.toLowerCase().includes("{placeholder_search}")) {{
                            target = ta;
                            break;
                        }}
                    }}
                    if (!target && textareas.length > 0) target = textareas[0];
                    
                    if (target) {{
                        const existing = target.value ? (target.value.trim() + " ") : "";
                        const newVal = existing + text;
                        const nativeSetter = Object.getOwnPropertyDescriptor(window.parent.HTMLTextAreaElement.prototype, "value").set;
                        nativeSetter.call(target, newVal);
                        target.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        target.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    }}
                }} catch (err) {{
                    status.innerText = "Voice captured (copy from below if needed).";
                }}
            }};
            
            recognition.onerror = (e) => {{
                status.innerText = "Mic error: " + e.error;
                btn.style.background = "linear-gradient(135deg, #2563EB, #7C3AED)";
                btn.innerText = "🎤 Speak Answer";
            }};
            
            recognition.onend = () => {{
                btn.style.background = "linear-gradient(135deg, #2563EB, #7C3AED)";
                btn.innerText = "🎤 Speak Answer";
                if (status.innerText === "Listening... Speak now.") {{
                    status.innerText = "Stopped.";
                }}
            }};
        }}
    </script>
    """
    components.html(html_code, height=85)

def render_top_navigation():
    avatar_char = st.session_state.user_data['name'][0].upper() if st.session_state.user_data else "U"
    user_display = st.session_state.user_data['name'] if st.session_state.user_data else "Guest"
    is_demo = st.session_state.user_data and st.session_state.user_data["email"] == "tarun@skillsync.ai"
    avatar_b64 = get_base64_image("assets/tarun_avatar.jpg") if is_demo else ""
    
    avatar_html = f'<img src="{avatar_b64}" class="nav-avatar-img" />' if avatar_b64 else f'<div class="nav-avatar" style="width: 32px; height: 32px; border-radius: 50%; background: linear-gradient(135deg, #2563EB, #7C3AED); display: flex; align-items: center; justify-content: center; color: white; font-weight: 600; font-size: 0.9rem;">{avatar_char}</div>'
    
    st.markdown("""
    <style>
    .top-nav-container { padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); margin-bottom: 20px; }
    </style>
    <div class="top-nav-container"></div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns([1.1, 1.6, 1.8, 1.2])
    with col1:
        if st.button("🚀 SkillSync AI", type="tertiary", use_container_width=True, key="logo_btn"):
            st.session_state.page = "Dashboard"
            st.rerun()
    with col2:
        n_col1, n_col2, n_col3 = st.columns(3)
        with n_col1:
            if st.button("🏠 Home", use_container_width=True, key="nav_home_btn"):
                st.session_state.page = "Dashboard"
                st.rerun()
        with n_col2:
            if st.button("👤 Profile", use_container_width=True, key="nav_profile_btn"):
                st.session_state.page = "Profile"
                st.rerun()
        with n_col3:
            if st.button("⚙️ Settings", use_container_width=True, key="nav_settings_btn"):
                st.session_state.page = "Settings"
                st.rerun()
    with col3:
        top_placeholder = "Search syllabus, exams, topics..." if st.session_state.career_track == "Government Exams" else "Search templates, jobs, skills..."
        search_query = st.text_input("Search", placeholder=top_placeholder, label_visibility="collapsed", key="top_search")
        if search_query:
            st.session_state.search_query = search_query
    with col4:
        if st.session_state.logged_in:
            c_bell, c_prof = st.columns([1, 2])
            with c_bell:
                if st.button("🔔 (3)", key="top_nav_bell"):
                    notif_msg = "You have 3 new exam notifications!" if st.session_state.career_track == "Government Exams" else "You have 3 new skill matches!"
                    st.toast(notif_msg)
            with c_prof:
                if st.button(f"👤 {user_display}", key="top_nav_prof"):
                    st.session_state.page = "Profile"
                    st.rerun()
        else:
            c_login, c_reg = st.columns(2)
            with c_login:
                if st.button("Sign In"):
                    st.session_state.page = "login"
                    st.rerun()
            with c_reg:
                if st.button("Register"):
                    st.session_state.page = "register"
                    st.rerun()

# ==========================================
# AUTHENTICATION VIEWS
# ==========================================

def render_login():
    col_l, col_m, col_r = st.columns([1, 2.5, 1])
    with col_m:
        with st.container(border=True):
            st.markdown('<div class="theme-strong" style="text-align: center; font-size: 2.2rem; font-weight: bold;">🚀 SkillSync AI</div>', unsafe_allow_html=True)
            st.markdown('<p style="text-align: center; color: #94A3B8; margin-bottom: 20px;">Your AI Career Copilot</p>', unsafe_allow_html=True)
            
            # Center the image perfectly
            img_col1, img_col2, img_col3 = st.columns([1, 2, 1])
            with img_col2:
                st.image("assets/login_bg.jpg", use_container_width=True)
            
            st.write("")
            
            email = st.text_input("Email Address", placeholder="tarun@skillsync.ai", key="login_email")
            password = st.text_input("Password", type="password", placeholder="••••••••", key="login_password")
            
            c1, c2 = st.columns(2)
            with c1:
                remember_me = st.checkbox("Remember Me")
            with c2:
                st.markdown("<div style='text-align: right;'><a href='#' style='color: #4ADE80; text-decoration: none; font-size: 0.9rem;'>Forgot Password?</a></div>", unsafe_allow_html=True)
            
            st.write("")
            if st.button("Login", use_container_width=True):
                if not email or not password:
                    st.error("Please enter both email and password.")
                else:
                    user = login_user(email, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.guest_mode = False
                        st.session_state.user_data = {
                            "id": user[0], "name": user[1], "email": user[2],
                            "college": user[4], "branch": user[5], "grad_year": user[6],
                            "linkedin": user[7] if len(user)>7 else "",
                            "github": user[8] if len(user)>8 else "",
                            "youtube": user[9] if len(user)>9 else "",
                            "instagram": user[10] if len(user)>10 else "",
                            "portfolio": user[11] if len(user)>11 else "",
                            "leetcode_username": user[12] if len(user)>12 else "",
                            "user_track": user[13] if len(user)>13 else ""
                        }
                        st.session_state.chat_history = [
                            {"role": "ai", "content": f"Hello {user[1]}! I am your SkillSync AI Career Coach. Let's audit your skill gap!"}
                        ]
                        # Check if track already set
                        saved_track = st.session_state.user_data.get("user_track", "")
                        if saved_track == "Government Exams":
                            st.session_state.career_track = "Government Exams"
                            st.session_state.job_role = "UPSC Civil Services"
                            st.session_state.user_track_selected = True
                            st.session_state.page = "Dashboard"
                        elif saved_track == "Corporate & Tech":
                            st.session_state.career_track = "Corporate & Tech"
                            st.session_state.user_track_selected = True
                            st.session_state.page = "Dashboard"
                        else:
                            st.session_state.user_track_selected = False
                            st.session_state.page = "TrackSelection"
                        
                        if remember_me:
                            try:
                                import json
                                with open("auth.json", "w") as f:
                                    json.dump(st.session_state.user_data, f)
                            except:
                                pass
                        
                        st.success("Logged in successfully!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")
                        
            st.markdown("<hr style='margin: 15px 0; border-color: rgba(255,255,255,0.1);'/>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #94A3B8; margin-bottom: 10px;'>Don't have an account?</p>", unsafe_allow_html=True)
            if st.button("Create New Account", use_container_width=True):
                st.session_state.page = "register"
                st.rerun()
            st.markdown("<hr style='margin: 10px 0; border-color: rgba(255,255,255,0.06);'/>", unsafe_allow_html=True)
            if st.button("👁️ Continue as Guest (Preview Mode)", use_container_width=True):
                st.session_state.guest_mode = True
                st.session_state.logged_in = False
                st.session_state.user_data = {"name": "Guest", "email": "", "id": 0, "college": "", "branch": "", "grad_year": "", "linkedin": "", "github": "", "youtube": "", "instagram": "", "portfolio": "", "leetcode_username": ""}
                st.session_state.page = "Dashboard"
                st.rerun()
        

def render_register():
    col_l, col_m, col_r = st.columns([1, 2.5, 1])
    with col_m:
        with st.container(border=True):
            st.markdown('<div class="theme-strong" style="text-align: center; font-size: 1.8rem; font-weight: bold;">Register Account</div>', unsafe_allow_html=True)
            st.markdown('<p style="text-align: center; color: #94A3B8; margin-bottom: 25px;">Start your SkillSync AI journey</p>', unsafe_allow_html=True)
            
            full_name = st.text_input("Full Name", placeholder="Tarun Singh")
            email = st.text_input("Email Address", placeholder="tarun@skillsync.ai")
            
            c1, c2 = st.columns(2)
            with c1:
                password = st.text_input("Password", type="password", placeholder="••••••••")
            with c2:
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="••••••••")
                
            college = st.text_input("College / University", placeholder="Stanford University")
            
            c3, c4 = st.columns(2)
            with c3:
                branch = st.text_input("Branch / Major", placeholder="Computer Science")
            with c4:
                grad_year = st.text_input("Graduation Year", placeholder="2027")
                
            st.write("")
            if st.button("Register Now", use_container_width=True):
                if not full_name or not email or not password or not college or not branch or not grad_year:
                    st.error("All fields are required!")
                elif password != confirm_password:
                    st.error("Passwords do not match!")
                else:
                    success, msg = register_user(full_name, email, password, college, branch, grad_year)
                    if success:
                        st.success("Registration Successful! Please Login.")
                        st.session_state.page = "login"
                        st.rerun()
                    else:
                        st.error(msg)
                        
            st.markdown("<hr style='margin: 15px 0; border-color: rgba(255,255,255,0.1);'/>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #94A3B8; margin-bottom: 10px;'>Already have an account?</p>", unsafe_allow_html=True)
            if st.button("Back to Login", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
        

# ==========================================
# CORE SIDEBAR NAVIGATION
# ==========================================

def render_sidebar():
    user_name = st.session_state.user_data["name"] if st.session_state.user_data else "Tarun Singh"
    user_role = "Your AI Career Copilot"
    
    st.sidebar.markdown(f"""
    <div class="profile-avatar-container">
        <div class="profile-avatar-logo">🤖</div>
        <div class="profile-info">
            <div class="profile-name">SkillSync AI</div>
            <div class="profile-role">{user_role}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.guest_mode:
        st.sidebar.markdown("### Career Track (Guest)")
        track = st.sidebar.radio("Select Track", ["Corporate & Tech", "Government Exams"], index=0 if st.session_state.career_track == "Corporate & Tech" else 1, label_visibility="collapsed")
        if track != st.session_state.career_track:
            st.session_state.career_track = track
            if track == "Government Exams":
                st.session_state.job_role = "UPSC Civil Services"
            else:
                st.session_state.job_role = "Data Scientist"
            st.rerun()
    else:
        # Fixed track for logged in user - user cannot change after login
        track_icon = "📚" if st.session_state.career_track == "Government Exams" else "🖥️"
        track_color = "#A78BFA" if st.session_state.career_track == "Government Exams" else "#60A5FA"
        st.sidebar.markdown(f"""
        <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 10px; padding: 10px 14px; margin-bottom: 15px;">
            <div style="font-size: 0.72rem; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.5px;">Active Track</div>
            <div style="font-size: 0.92rem; font-weight: 700; color: {track_color}; margin-top: 2px;">{track_icon} {st.session_state.career_track}</div>
        </div>
        """, unsafe_allow_html=True)

    is_govt = st.session_state.career_track == "Government Exams"
    syllabus_or_gap = "Syllabus Tracker" if is_govt else "Skill Gap"

    menu_items = [
        ("Dashboard", "📊", ""),
        ("Resume Analyzer", "📄", ""),
        ("Resume Builder", "📝", "New"),
        ("ATS Score", "🎯", ""),
        (syllabus_or_gap, "🔍", ""),
        ("AI Career Coach", "🤖", ""),
        ("Mock Interview", "🎤", "Live"),
        ("Language Test", "🧪", "New"),
        ("Quiz", "📝", "New"),
        ("Career Roadmap", "🗺️", ""),
        ("Cover Letter", "📝", ""),
        ("Courses", "🎓", ""),
        ("Job Match", "⚡", ""),
        ("Progress Tracker", "📈", ""),
        ("Achievements", "🏆", ""),
        ("Profile", "👤", ""),
        ("Settings", "⚙️", "")
    ]
    
    if is_govt:
        # Government track: remove all IT/coding pages
        exclude_pages = ["Resume Analyzer", "Resume Builder", "ATS Score", "Cover Letter", "Job Match", "Language Test"]
        menu_items = [item for item in menu_items if item[0] not in exclude_pages]
    
    st.sidebar.markdown("### Navigation")
    for label, icon, badge in menu_items:
        # Map Syllabus Tracker to Skill Gap page internally
        target_page = "Skill Gap" if label == "Syllabus Tracker" else label
        is_active = st.session_state.page == target_page or (label == "Syllabus Tracker" and st.session_state.page == "Skill Gap")
        
        btn_label = f"{icon}  {label}"
        if badge:
            btn_label += f" [{badge}]"
        if is_active:
            btn_label = f"▶ {btn_label}"
            
        if st.sidebar.button(btn_label, key=f"nav_{label}", use_container_width=True):
            if not st.session_state.logged_in and not st.session_state.guest_mode and target_page != "Dashboard":
                st.session_state.page = "login"
            else:
                st.session_state.page = target_page
            st.rerun()
    
    # Guest mode banner
    if st.session_state.guest_mode:
        st.sidebar.markdown("---")
        st.sidebar.warning("👁️ **Guest Mode** — Progress not saved. Register to unlock full features!")
        if st.sidebar.button("📝 Register Now", use_container_width=True):
            st.session_state.page = "register"
            st.session_state.guest_mode = False
            st.rerun()
        if st.sidebar.button("🔑 Login", use_container_width=True, key="sidebar_login"):
            st.session_state.page = "login"
            st.session_state.guest_mode = False
            st.rerun()
    elif st.session_state.logged_in:
        st.sidebar.markdown("---")
        if st.sidebar.button("🚪 Logout", use_container_width=True):
            import os
            if os.path.exists("auth.json"):
                try:
                    os.remove("auth.json")
                except:
                    pass
            st.session_state.logged_in = False
            st.session_state.guest_mode = False
            st.session_state.user_data = None
            st.session_state.user_track_selected = False
            st.session_state.page = "login"
            st.rerun()

# ==========================================
# CORE GAUGES & METRIC RENDERERS
# ==========================================

def render_gauge(score, title, subtext, border_class, color="#2563EB"):
    offset = int(150 - (150 * score / 100))
    return f"""
    <div class="metric-card-custom {border_class}" style="display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 16px;">
        <div style="text-align: left;">
            <span class="metric-label-custom" style="font-size: 0.8rem;">{title}</span>
            <div class="metric-val-custom" style="font-size:1.6rem; margin-top: 2px;">{score}%</div>
            <span class="metric-subtext-custom" style="font-size: 0.72rem; color: #94A3B8; font-weight: 500;">{subtext}</span>
        </div>
        <svg width="60" height="60">
            <circle cx="30" cy="30" r="24" stroke="rgba(148,163,184,0.2)" stroke-width="5" fill="transparent" />
            <circle cx="30" cy="30" r="24" stroke="{color}" stroke-width="5" stroke-dasharray="150" stroke-dashoffset="{offset}" stroke-linecap="round" fill="transparent" style="transform: rotate(-90deg); transform-origin: 50% 50%;" />
            <text x="30" y="34" class="gauge-svg-text" fill="#fff" font-size="11" font-family="'Poppins'" font-weight="700" text-anchor="middle">{score}%</text>
        </svg>
    </div>
    """

def render_stat_card(val, title, subtext, border_class, icon):
    return f"""
    <div class="metric-card-custom {border_class}" style="display: flex; align-items: center; gap: 12px; padding: 16px; min-height: 92px;">
        <div style="font-size: 2.2rem; line-height: 1;">{icon}</div>
        <div style="text-align: left;">
            <span class="metric-label-custom" style="font-size: 0.8rem;">{title}</span>
            <div class="metric-val-custom" style="font-size:1.6rem; margin-top: 2px;">{val}</div>
            <span class="metric-subtext-custom" style="font-size: 0.72rem; color: #94A3B8; font-weight: 500;">{subtext}</span>
        </div>
    </div>
    """


def render_skill_heatmap(user_id: int, is_govt: bool, job_role: str):
    """Render a color-coded Skill / Subject Heat Map based on quiz & language test scores."""
    tiles = []
    if is_govt:
        history = get_quiz_history(user_id, "govt") if user_id > 0 else []
        score_map = {h["topic"].lower(): h["best_score"] for h in history}
        studied = set(s.lower() for s in st.session_state.get("studied_subjects", []))
        subjects = GOVT_EXAMS.get(job_role, [])
        for sub in subjects:
            sc = score_map.get(sub.lower())
            if sc is None:
                # Try partial match with quiz topics
                for k, v in score_map.items():
                    if k in sub.lower() or sub.lower() in k:
                        sc = v
                        break
            if sc is not None:
                status_pct = sc
                label_txt = f"{sc}% Quiz"
            elif sub.lower() in studied:
                status_pct = 75
                label_txt = "Studied"
            else:
                status_pct = -1
                label_txt = "Pending"
            tiles.append((sub, status_pct, label_txt))
        # Add extra quiz topics not in subject list
        for h in history[:4]:
            if not any(h["topic"].lower() == t[0].lower() for t in tiles):
                tiles.append((h["topic"], h["best_score"], f"{h['best_score']}% Quiz"))
    else:
        # Languages tested
        for lang in ["C", "C++", "Python", "Java", "JavaScript", "SQL", "Data Structures"]:
            prog = get_language_progress(user_id, lang) if user_id > 0 else {}
            if prog:
                avg_pct = int((sum(prog.values()) / len(prog)) * 10)
                tiles.append((lang, avg_pct, f"{avg_pct}% Test"))
            else:
                tiles.append((lang, -1, "Not Tested"))
        # Tech quiz history
        history = get_quiz_history(user_id, "tech") if user_id > 0 else []
        for h in history[:5]:
            tiles.append((f"{h['topic']}", h["best_score"], f"{h['best_score']}% Quiz"))

    if not tiles:
        return

    st.markdown("### 🌡️ Skill & Readiness Heat Map")
    cols_per_row = 4
    for i in range(0, min(len(tiles), 12), cols_per_row):
        cols = st.columns(cols_per_row)
        for j in range(cols_per_row):
            if i + j < min(len(tiles), 12):
                name, pct, badge = tiles[i + j]
                if pct >= 70:
                    bg, border, txt_c = "rgba(34,197,94,0.14)", "rgba(34,197,94,0.45)", "#22C55E"
                elif pct >= 50:
                    bg, border, txt_c = "rgba(245,158,11,0.14)", "rgba(245,158,11,0.45)", "#F59E0B"
                elif pct >= 0:
                    bg, border, txt_c = "rgba(239,68,68,0.14)", "rgba(239,68,68,0.45)", "#EF4444"
                else:
                    bg, border, txt_c = "rgba(148,163,184,0.08)", "rgba(148,163,184,0.25)", "#94A3B8"
                with cols[j]:
                    st.markdown(f"""
                    <div class="heatmap-tile" style="background:{bg}; border:1px solid {border}; border-radius:12px; padding:10px 12px; margin-bottom:8px;">
                        <div class="heatmap-title" style="font-weight:600; font-size:0.84rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{name}</div>
                        <div style="font-size:0.75rem; font-weight:700; color:{txt_c}; margin-top:3px;">{badge}</div>
                    </div>
                    """, unsafe_allow_html=True)

# ==========================================
# PAGE COMPONENT RENDERERS
# ==========================================

def render_dashboard_page():
    # 75% Left column / 25% Right Panel Layout
    col_main, col_side = st.columns([3, 1.15])
    
    user_name = st.session_state.user_data["name"] if st.session_state.user_data else "User"
    is_demo = st.session_state.user_data and st.session_state.user_data["email"] == "tarun@skillsync.ai"
    
    avatar_b64 = get_base64_image("assets/tarun_avatar.jpg") if is_demo else ""
    banner_b64 = get_base64_image("assets/dashboard_banner.jpg")
    
    # Ensure active role matches active career track
    if st.session_state.career_track == "Government Exams":
        if st.session_state.job_role not in GOVT_EXAMS:
            st.session_state.job_role = "UPSC Civil Services"
    else:
        if st.session_state.job_role not in JOB_SKILLS:
            st.session_state.job_role = "Data Scientist"

    # Compute dynamic stats
    required_skills = JOB_SKILLS.get(st.session_state.job_role, [])
    ats_score = calculate_ats_score(st.session_state.skills, required_skills) if st.session_state.resume_text else 0
    skills_detected = len(st.session_state.skills)
    missing_skills = get_skill_gap(st.session_state.skills, st.session_state.job_role)
    missing_count = len(missing_skills)
    
    # Career score: base 40 (profile) + 60% of ATS score if resume exists
    career_score = 40 + int(ats_score * 0.6) if st.session_state.resume_text else 40
    
    # ------------------ LEFT COLUMN (MAIN) ------------------
    with col_main:
        # Top Row: Welcome, Search and Action dropdowns
        t_col1, t_col2, t_col3 = st.columns([1.6, 1.1, 1.3])
        with t_col1:
            welcome_text = "Welcome back," if st.session_state.logged_in else "Welcome to SkillSync,"
            st.markdown(f'<h2 style="margin:0; font-family:\'Poppins\'; font-size: 1.7rem;">{welcome_text}</h2>', unsafe_allow_html=True)
            st.markdown(f'<h2 style="margin:2px 0 0 0; font-family:\'Poppins\'; font-size: 2.1rem; line-height:1;">{user_name}</h2>', unsafe_allow_html=True)
            st.markdown('<p style="margin:6px 0 0 0; color:#94A3B8; font-size:0.88rem;">Ready to build your dream career today?</p>', unsafe_allow_html=True)
        with t_col2:
            st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
            dash_search_placeholder = "Search syllabus, exams..." if st.session_state.career_track == "Government Exams" else "Search anything..."
            search_query_dash = st.text_input("Search Dash", placeholder=dash_search_placeholder, label_visibility="collapsed", key="dash_search")
            if search_query_dash:
                st.session_state.search_query = search_query_dash
        with t_col3:
            st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
            if st.session_state.logged_in:
                c_bell, c_prof = st.columns([1, 2])
                with c_bell:
                    if st.button("🔔 (3)"):
                        dash_toast = "You have 3 new exam notifications!" if st.session_state.career_track == "Government Exams" else "You have 3 new skill matches!"
                        st.toast(dash_toast)
                with c_prof:
                    if st.button(f"👤 {user_name}"):
                        st.session_state.page = "Profile"
                        st.rerun()
            else:
                c_login, c_reg = st.columns(2)
                with c_login:
                    if st.button("Sign In", key="dash_login"):
                        st.session_state.page = "login"
                        st.rerun()
                with c_reg:
                    if st.button("Register", key="dash_reg"):
                        st.session_state.page = "register"
                        st.rerun()
            
        st.write("")
        
        # Hero Section
        st.markdown(f"""
        <div class="glass-container" style="display: flex; justify-content: space-between; align-items: center; background: linear-gradient(135deg, rgba(37, 99, 235, 0.22) 0%, rgba(124, 58, 237, 0.18) 100%); border-color: rgba(37, 99, 235, 0.22); min-height: 180px; padding: 24px;">
            <div style="flex: 1.3; padding-right: 15px;">
                <div class="hero-quote-box" style="margin-bottom: 0;">
                    <p class="theme-subtext" style="margin: 0; font-style: italic; font-size: 0.95rem; line-height: 1.5; font-family: 'Inter';">" AI is not just the future, <br/>it's your competitive advantage today.. "</p>
                    <span style="font-size: 0.85rem; color: #7C3AED; font-weight: 600; display: block; margin-top: 6px;">- SkillSync AI</span>
                </div>
            </div>
            <div style="flex: 1; text-align: right; display: flex; justify-content: flex-end;">
                <img src="{banner_b64}" style="width: 280px; border-radius: 14px; border: 1.5px solid rgba(255,255,255,0.08); box-shadow: 0 10px 25px rgba(0,0,0,0.4);" />
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.career_track == "Government Exams":
            user_id = st.session_state.user_data.get("id", 0) if st.session_state.user_data else 0
            req_subjects = GOVT_EXAMS.get(st.session_state.job_role, [])
            studied = len(st.session_state.get("studied_subjects", []))
            completion_pct = int((studied / max(1, len(req_subjects))) * 100)
            subjects_left = len(req_subjects) - studied
            ai_readiness = get_readiness_score(user_id) if user_id > 0 else 0
            if ai_readiness == 0 and completion_pct > 0:
                ai_readiness = int(completion_pct * 0.5)
            
            # Stats Row for Government Exams
            s_col1, s_col2, s_col3, s_col4 = st.columns(4)
            with s_col1:
                st.markdown(render_gauge(ai_readiness, "AI Readiness", "Exam Ready! 🎯" if ai_readiness >= 70 else "Keep Practicing! 📚", "m-blue", "#2563EB"), unsafe_allow_html=True)
            with s_col2:
                st.markdown(render_gauge(completion_pct, "Syllabus Covered", f"{studied}/{len(req_subjects)} Subjects", "m-purple", "#7C3AED"), unsafe_allow_html=True)
            with s_col3:
                st.markdown(render_stat_card(str(subjects_left), "Subjects Left", "Needs Study", "m-cyan", "⏳"), unsafe_allow_html=True)
            with s_col4:
                mock_attempts = 1 if st.session_state.activities["interview"] != "No attempts" else 0
                st.markdown(render_stat_card(f"{mock_attempts} Mock", "Exams Practiced", "Interactive Session", "m-green", "🎙️"), unsafe_allow_html=True)
        else:
            user_id = st.session_state.user_data.get("id", 0) if st.session_state.user_data else 0
            missing_count = len(missing_skills) if missing_skills else 0
            skills_detected = len(st.session_state.skills)
            
            req_skills_dash = JOB_SKILLS.get(st.session_state.job_role, [])
            if req_skills_dash:
                real_ats_dash = int(((len(req_skills_dash) - missing_count) / len(req_skills_dash)) * 100)
            else:
                real_ats_dash = 0
                
            ai_readiness = get_readiness_score(user_id) if user_id > 0 else 0
            if ai_readiness == 0 and real_ats_dash > 0:
                ai_readiness = int(real_ats_dash * 0.5)
            
            # Stats Row (4 custom metric cards)
            s_col1, s_col2, s_col3, s_col4 = st.columns(4)
            with s_col1:
                st.markdown(render_gauge(ai_readiness, "AI Readiness", "Company Ready! 🔥" if ai_readiness >= 70 else "Take Tests & Quiz ⚙️", "m-blue", "#2563EB"), unsafe_allow_html=True)
            with s_col2:
                st.markdown(render_gauge(real_ats_dash, "ATS Score", "Good Score 👍" if real_ats_dash > 70 else "Needs Improvement ⚠️", "m-purple", "#7C3AED"), unsafe_allow_html=True)
            with s_col3:
                st.markdown(render_stat_card(str(skills_detected), "Skills Detected", "Strong Skills 💪" if skills_detected > 4 else "Analyze Resume 📄", "m-cyan", "🛡️"), unsafe_allow_html=True)
            with s_col4:
                st.markdown(render_stat_card(str(missing_count), "Missing Skills", "Improve Now 🎯" if missing_count > 0 else "Fully Ready! 🎉", "m-green", "⚠️"), unsafe_allow_html=True)
            
        st.write("")
        render_skill_heatmap(user_id, st.session_state.career_track == "Government Exams", st.session_state.job_role)
        st.write("")
        
        if st.session_state.career_track == "Government Exams":
            feature_pages = [
                ("Skill Gap", "🔍📡", "Track syllabus coverage.\n- Manual checklists\n- Mark studied subjects\n- Check remaining topics", "Check Syllabus →", "#2563EB"),
                ("Mock Interview", "👥🎙️", "Practice AI interviews.\n- UPSC Civil Services\n- SSC CGL / Bank PO\n- State PCS Boards", "Start Interview →", "#7C3AED"),
                ("Quiz", "📝🎯", "Topic-wise MCQ Quiz.\n- Exam-focused questions\n- Instant AI evaluation\n- Clear explanations", "Take Quiz →", "#60A5FA"),
                ("Career Roadmap", "🗺️🛣️", "Exam preparation path.\n- Phase-wise roadmaps\n- Core syllabus goals\n- Target timeline", "View Roadmap →", "#22C55E"),
                ("AI Career Coach", "🤖💬", "AI Guidance chat.\n- Exam Strategy advice\n- GS Guidance\n- Interview panel prep", "Ask AI Coach →", "#D97706"),
                ("Courses", "🎓📚", "Study materials.\n- NCERT Reference books\n- GS subject courses\n- CSAT guides", "Explore Courses →", "#22C55E"),
            ]
        else:
            feature_pages = [
                ("Skill Gap", "🔍📡", "Identify missing skills.\n- Compare with ATS\n- Highlight weak areas", "Check Gap →", "#2563EB"),
                ("Mock Interview", "👥🎙️", "Practice AI interviews.\n- Technical Questions\n- LeetCode prep\n- HR Scenarios", "Start Interview →", "#7C3AED"),
                ("Language Test", "🧪💻", "Language mastery test.\n- 3 progressive levels\n- Code evaluation\n- Company ready certificate", "Start Test →", "#8B5CF6"),
                ("Quiz", "📝🎯", "Technical MCQ Quiz.\n- CS Fundamentals\n- DSA & Systems\n- Instant evaluation", "Take Quiz →", "#60A5FA"),
                ("Career Roadmap", "🗺️🛣️", "Personalized steps.\n- Step-by-step path\n- Milestones\n- Expected timeline", "View Roadmap →", "#22C55E"),
                ("AI Career Coach", "🤖💬", "AI Guidance chat.\n- Ask questions\n- Get instant help\n- Career advice", "Ask AI Coach →", "#D97706"),
                ("Courses", "🎓📚", "Upskill yourself.\n- Recommended courses\n- External links\n- Skill focused", "Explore Courses →", "#22C55E"),
                ("Resume Analyzer", "💻📄", "Analyze resume.\n- Upload PDF\n- View structure\n- Parse skills", "Analyze Now →", "#2563EB"),
                ("Job Match", "⚡💼", "Find job roles.\n- Matching score\n- Job descriptions\n- Next steps", "Find Jobs →", "#D97706"),
                ("Cover Letter", "📝✉️", "Generate cover letters.\n- Unique & Premium\n- AI Generated\n- Ready to use", "Create Letter →", "#7C3AED")
            ]

        for i in range(0, len(feature_pages), 4):
            cols = st.columns(4)
            for j in range(4):
                if i + j < len(feature_pages):
                    label, icon, desc, cta, color_code = feature_pages[i+j]
                    card_display_name = "Syllabus Tracker" if (label == "Skill Gap" and st.session_state.career_track == "Government Exams") else label
                    with cols[j]:
                        with st.expander(f"{icon} {card_display_name}"):
                            st.markdown(f"<span class='theme-subtext' style='font-size: 0.85rem;'>{desc}</span>", unsafe_allow_html=True)
                            st.write("")
                            if st.button(cta, key=f"dash_btn_{label}_{i}_{j}", use_container_width=True):
                                if not st.session_state.logged_in and not st.session_state.guest_mode:
                                    st.session_state.page = "login"
                                else:
                                    st.session_state.page = label
                                st.rerun()
        st.write("")
        
        # Bottom Footer Blocks (3 columns)
        f_col1, f_col2, f_col3 = st.columns([1.4, 1.4, 1.2])
        if st.session_state.career_track == "Government Exams":
            with f_col1:
                st.markdown("""
                <div class="glass-container" style="padding: 18px; min-height: 125px;">
                    <div class="card-heading" style="display: flex; align-items: center; gap: 8px; font-weight:600; font-size:0.95rem;">
                        <span>💡</span> Daily AI Government Tip
                    </div>
                    <p class="theme-subtext" style="font-size: 0.85rem; margin: 8px 0 0 0; line-height: 1.45;">Focus on GS answer writing structure. Content accuracy and keyword placement matter most!</p>
                </div>
                """, unsafe_allow_html=True)
            with f_col2:
                st.markdown("""
                <div class="glass-container" style="padding: 18px; min-height: 125px;">
                    <div class="card-heading" style="display: flex; align-items: center; gap: 8px; font-weight:600; font-size:0.95rem;">
                        <span>📝</span> Quick Topic Quiz
                    </div>
                    <p style="font-size: 0.85rem; margin: 8px 0 10px 0; line-height: 1.45;">Test your preparation with AI-generated Polity, Economy, Quant, and GS MCQs.</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Take Topic Quiz →", key="btn_gov_quiz_quick"):
                    st.session_state.page = "Quiz"
                    st.rerun()
            with f_col3:
                st.markdown("""
                <div class="glass-container" style="padding: 18px; min-height: 125px;">
                    <div class="card-heading" style="display: flex; align-items: center; gap: 8px; font-weight:600; font-size:0.95rem;">
                        <span>🏆</span> Your Level: Aspirant Master
                    </div>
                    <div class="theme-subtext" style="font-size:0.8rem; margin: 8px 0 4px 0; display:flex; justify-content:space-between;">
                        <span>Level 2</span>
                        <span>350 / 1000 XP</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.progress(350 / 1000)
        else:
            with f_col1:
                st.markdown("""
                <div class="glass-container" style="padding: 18px; min-height: 125px;">
                    <div class="card-heading" style="display: flex; align-items: center; gap: 8px; font-weight:600; font-size:0.95rem;">
                        <span>💡</span> Daily AI Career Tip
                    </div>
                    <p class="theme-subtext" style="font-size: 0.85rem; margin: 8px 0 0 0; line-height: 1.45;">Focus on building real-world projects. Employers love practical experience!</p>
                </div>
                """, unsafe_allow_html=True)
            with f_col2:
                leetcode_user = st.session_state.user_data.get("leetcode_username", "") if st.session_state.user_data else ""
                
                with st.container(border=True):
                    st.markdown("<span class='card-heading' style='font-weight:600; font-size: 0.95rem;'>🎯 LeetCode Challenge Tracker</span>", unsafe_allow_html=True)
                    if leetcode_user:
                        stats = get_leetcode_stats(leetcode_user)
                        if stats:
                            st.write(f"👤 **{leetcode_user}** | Solved: **{stats.get('All', 0)}**")
                            st.caption(f"🟢 Easy: {stats.get('Easy', 0)} | 🟡 Medium: {stats.get('Medium', 0)} | 🔴 Hard: {stats.get('Hard', 0)}")
                        else:
                            st.warning("Could not fetch stats. Check username.")
                        
                        if st.button("Disconnect Profile", key="btn_disconnect_lc", use_container_width=True):
                            if st.session_state.user_data:
                                st.session_state.user_data["leetcode_username"] = ""
                                uid = st.session_state.user_data.get("id", 0)
                                if uid > 0:
                                    import sqlite3
                                    conn = sqlite3.connect("database/users.db")
                                    conn.execute("UPDATE users SET leetcode_username='' WHERE id=?", (uid,))
                                    conn.commit()
                                    conn.close()
                            st.rerun()
                    else:
                        lc_input = st.text_input("Enter LeetCode Username", placeholder="e.g. pilanitarun", key="lc_user_input", label_visibility="collapsed")
                        if st.button("Connect LeetCode", key="btn_connect_lc", use_container_width=True):
                            if lc_input and st.session_state.user_data is not None:
                                uid = st.session_state.user_data.get("id", 0)
                                if uid > 0:
                                    import sqlite3
                                    conn = sqlite3.connect("database/users.db")
                                    conn.execute("UPDATE users SET leetcode_username=? WHERE id=?", (lc_input, uid))
                                    conn.commit()
                                    conn.close()
                                st.session_state.user_data["leetcode_username"] = lc_input
                                st.success("LeetCode profile connected!")
                                st.rerun()
            with f_col3:
                st.markdown("""
                <div class="glass-container" style="padding: 18px; min-height: 125px;">
                    <div class="card-heading" style="display: flex; align-items: center; gap: 8px; font-weight:600; font-size:0.95rem;">
                        <span>🏆</span> Your Level: Career Achiever
                    </div>
                    <div class="theme-subtext" style="font-size:0.8rem; margin: 8px 0 4px 0; display:flex; justify-content:space-between;">
                        <span>Level 5</span>
                        <span>650 / 1000 XP</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.progress(650 / 1000)
            
    # ------------------ RIGHT SIDEBAR PANEL ------------------
    with col_side:
        if st.session_state.career_track == "Government Exams":
            # Target Exam Profile Box
            with st.container(border=True):
                st.markdown("<span class='card-heading' style='font-weight:600; font-size: 1rem;'>Target Exam Profile</span>", unsafe_allow_html=True)
                avatar_preview_html = f'<div class="resume-avatar-preview" style="width: 44px; height: 44px; border-radius: 50%; background: linear-gradient(135deg, #2563EB, #7C3AED); display: flex; align-items: center; justify-content: center; color: white; font-weight: 700; font-size: 1.15rem;">{user_name[0].upper()}</div>'
                
                # Compute syllabus completion percentage
                req_subjects = GOVT_EXAMS.get(st.session_state.job_role, [])
                studied = len(st.session_state.get("studied_subjects", []))
                completion_pct = int((studied / max(1, len(req_subjects))) * 100)
                
                st.markdown(f"""
                <div class="resume-preview-card" style="padding: 15px;">
                    <div class="resume-preview-header" style="margin-bottom: 15px;">
                        {avatar_preview_html}
                        <div>
                            <h5 class="resume-title-preview">{user_name}</h5>
                            <p class="resume-subtitle-preview">{st.session_state.job_role}</p>
                        </div>
                    </div>
                    <div class="resume-section-title">Syllabus Completion</div>
                    <div style="font-size: 1.2rem; font-weight: 700; color: #4ADE80; margin-bottom: 5px;">{completion_pct}% Done</div>
                    <div class="resume-skill-bar"><div class="resume-skill-fill" style="width: {completion_pct}%; background-color: #4ADE80 !important;"></div></div>
                </div>
                """, unsafe_allow_html=True)
                st.write("")
                if st.button("Update Tracker", key="right_update_tracker", use_container_width=True):
                    st.session_state.page = "Syllabus Tracker"
                    st.rerun()
                    
            # Recent Activity Box for Govt Track
            with st.container(border=True):
                st.markdown("<h4 style='font-size: 1rem; margin-bottom: 15px;'>Recent Activity</h4>", unsafe_allow_html=True)
                activities = [
                    ("🔍", "Syllabus tracked", st.session_state.activities["skill_gap"]),
                    ("✔️", "Mock exam practiced", st.session_state.activities["interview"]),
                    ("🗺️", "Preparation roadmap built", st.session_state.activities["roadmap"]),
                ]
                for icon, title, time in activities:
                    st.markdown(f"""
                    <div class="activity-item">
                        <div class="activity-icon-container">{icon}</div>
                        <div class="activity-info-box">
                            <span class="activity-title">{title}</span>
                            <span class="activity-time">{time}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            # Your Resume Box
            with st.container(border=True):
                r_head_col1, r_head_col2 = st.columns([2, 1])
                with r_head_col1:
                    st.markdown("<span class='card-heading' style='font-weight:600; font-size: 1rem;'>Your Resume</span>", unsafe_allow_html=True)
                with r_head_col2:
                    if st.button("View Full", key="dash_view_full", use_container_width=True):
                        st.session_state.page = "Resume Analyzer"
                        st.rerun()

                avatar_preview_html = f'<img src="{avatar_b64}" class="resume-avatar-preview" />' if avatar_b64 else f'<div class="resume-avatar-preview" style="width: 44px; height: 44px; border-radius: 50%; background: linear-gradient(135deg, #2563EB, #7C3AED); display: flex; align-items: center; justify-content: center; color: white; font-weight: 700; font-size: 1.15rem;">{user_name[0].upper()}</div>'

                # Skills bars renderer
                skills_html = ""
                if st.session_state.skills:
                    for sk in st.session_state.skills[:3]:
                        # Assign mock score
                        score_pct = 90 if sk == "Python" else (85 if sk == "SQL" else 80)
                        skills_html += f"""
                        <div class="resume-skill-row">
                            <span style="font-size:0.7rem; font-weight:600;">{sk}</span>
                            <div class="resume-skill-bar"><div class="resume-skill-fill" style="width: {score_pct}%;"></div></div>
                        </div>
                        """
                else:
                    skills_html = "<p style='font-size:0.72rem; color:#64748B !important; margin: 4px 0 0 0;'>No skills detected. Upload a resume PDF.</p>"

                college_display = st.session_state.user_data["college"] if st.session_state.user_data else "College"
                branch_display = st.session_state.user_data["branch"] if st.session_state.user_data else "CS"
                grad_display = st.session_state.user_data["grad_year"] if st.session_state.user_data else "2027"

                # Resume Miniature Card
                st.markdown(f"""
                <div class="resume-preview-card">
                    <div class="resume-preview-header">
                        {avatar_preview_html}
                        <div>
                            <h5 class="resume-title-preview">{user_name}</h5>
                            <p class="resume-subtitle-preview">{st.session_state.job_role}</p>
                        </div>
                    </div>

                    <div class="resume-section-title">Education Details</div>
                    <p style="font-size:0.75rem; font-weight:600; margin:0 0 2px 0;">{college_display}</p>
                    <p style="font-size:0.68rem; color:#64748B !important; margin:0 0 8px 0;">{branch_display} | Class of {grad_display}</p>

                    <div class="resume-section-title">Skills parsed</div>
                    {skills_html}
                </div>
                """, unsafe_allow_html=True)
                st.write("")
                if st.button("Upload New Resume", key="right_upload_res"):
                    st.session_state.page = "Resume Analyzer"
                    st.rerun()
            
            # Recent Activity Box
            with st.container(border=True):
                st.markdown("<h4 style='font-size: 1rem; margin-bottom: 15px;'>Recent Activity</h4>", unsafe_allow_html=True)

                resume_act = "Resume PDF analyzed" if st.session_state.resume_text else "No resume uploaded"
                ats_act = "ATS matching audited" if st.session_state.resume_text else "No audits performed"

                activities = [
                    ("📄", resume_act, st.session_state.activities["resume"]),
                    ("📡", ats_act, st.session_state.activities["skill_gap"]),
                    ("✔️", "Mock interview practiced", st.session_state.activities["interview"]),
                    ("🗺️", "Career roadmap built", st.session_state.activities["roadmap"]),
                    ("✉️", "Cover letter created", st.session_state.activities["cover_letter"])
                ]

                for icon, title, time in activities:
                    st.markdown(f"""
                    <div class="activity-item">
                        <div class="activity-icon-container">{icon}</div>
                        <div class="activity-info-box">
                            <span class="activity-title">{title}</span>
                            <span class="activity-time">{time}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)


def render_resume_analyzer_page():
    render_top_navigation()
    st.markdown('<div class="main-title">📄 Resume Analyzer</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Extract skills & analyze your resume structure with AI.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1.2])
    
    with col1:
        with st.container(border=True):
            st.subheader("Upload PDF Resume")
            uploaded_file = st.file_uploader("Upload PDF file", type=["pdf"])

            if uploaded_file:
                file_key = f"{uploaded_file.name}_{uploaded_file.size}"
                if st.session_state.get("last_parsed_file") != file_key:
                    with st.spinner("Extracting text and structure..."):
                        try:
                            uploaded_file.seek(0)
                            text = extract_text_from_pdf(uploaded_file)
                            st.session_state.resume_text = text
                            st.session_state.skills = extract_skills(text)
                            st.session_state.activities["resume"] = "Just now"
                            st.session_state.last_parsed_file = file_key
                            st.success("✅ Resume PDF parsed successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error parsing PDF: {e}")
        
        with st.container(border=True):
            st.subheader("Extracted Skills")
            if st.session_state.skills:
                st.write(st.session_state.skills)
            else:
                st.info("Upload a resume to automatically extract technical skills.")
        
    with col2:
        with st.container(border=True):
            st.subheader("Resume Preview & Extracted Structure")
            if st.session_state.resume_text:
                st.text_area("Extracted Resume Text (First 1,000 chars)", st.session_state.resume_text[:1000], height=200)
                st.markdown("""
                #### Structure Detected:
                - **Experience:** Identified 2 work details
                - **Projects:** Identified 3 projects
                - **Education:** Identified University details
                - **Certifications:** Identified 2 licenses
                """)
            else:
                st.markdown("""
                <div style="text-align: center; color: #94A3B8; padding: 40px 0;">
                    <div style="font-size: 3rem;">📄</div>
                    <p>Upload a resume PDF to view the structure analysis.</p>
                </div>
                """, unsafe_allow_html=True)

def render_ats_score_page():
    render_top_navigation()
    st.markdown('<div class="main-title">🎯 ATS Score</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Calculate your match rate against industry target keywords.</div>', unsafe_allow_html=True)
    
    if not st.session_state.resume_text:
        st.warning("⚠️ Please upload your resume on the **Resume Analyzer** page first.")
        return
        
    job_role = st.selectbox("Select Target Job Role", list(JOB_SKILLS.keys()), index=list(JOB_SKILLS.keys()).index(st.session_state.job_role))
    st.session_state.job_role = job_role
    
    required_skills = JOB_SKILLS[job_role]
    score = calculate_ats_score(st.session_state.skills, required_skills)
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        with st.container(border=True):
            st.subheader("Overall Match Score")

            stroke_dashoffset = int(440 - (440 * score / 100))
            svg_html = f"""
            <svg width="200" height="200" style="margin: 20px auto;">
                <circle cx="100" cy="100" r="70" stroke="rgba(255,255,255,0.05)" stroke-width="12" fill="transparent" />
                <circle cx="100" cy="100" r="70" stroke="#2563EB" stroke-width="12" stroke-dasharray="440" stroke-dashoffset="{stroke_dashoffset}" stroke-linecap="round" fill="transparent" style="transform: rotate(-90deg); transform-origin: 50% 50%;" />
                <text x="100" y="112" fill="#fff" font-size="34" font-family="'Poppins', sans-serif" font-weight="700" text-anchor="middle">{score}%</text>
            </svg>
            """
            st.markdown(svg_html, unsafe_allow_html=True)
            st.progress(score / 100)
        
    with col2:
        with st.container(border=True):
            st.subheader("Keyword Match Breakdown")

            matched = [s for s in required_skills if s.lower() in [us.lower() for us in st.session_state.skills]]
            missing = [s for s in required_skills if s.lower() not in [us.lower() for us in st.session_state.skills]]

            m_col1, m_col2 = st.columns(2)
            with m_col1:
                st.markdown("🟢 **Matching Keywords**")
                if matched:
                    for m in matched:
                        st.write(f"- {m}")
                else:
                    st.write("*None*")
            with m_col2:
                st.markdown("🔴 **Missing Keywords**")
                if missing:
                    for ms in missing:
                        st.write(f"- {ms}")
                else:
                    st.write("*Perfect cover!*")

            st.write("")
            st.subheader("Suggestions for Improvement")
            st.markdown("""
            - Add missing keywords natively in your experience achievements.
            - Avoid graphics, multi-column tables, or complex icons that confuse scanner pipelines.
            - Export using clean Unicode text formats.
            """)

def render_skill_gap_page():
    render_top_navigation()
    
    if st.session_state.career_track == "Government Exams":
        st.markdown('<div class="main-title">🔍 Syllabus Tracker</div>', unsafe_allow_html=True)
        st.markdown('<div class="subtitle">Track your preparation status for Government Exams by checking off studied subjects.</div>', unsafe_allow_html=True)
        
        # Ensure st.session_state.job_role is a govt exam, if not set it to the first key
        if st.session_state.job_role not in GOVT_EXAMS:
            st.session_state.job_role = list(GOVT_EXAMS.keys())[0]
            
        job_role = st.selectbox("Select Target Exam", list(GOVT_EXAMS.keys()), index=list(GOVT_EXAMS.keys()).index(st.session_state.job_role))
        st.session_state.job_role = job_role
        
        required_subjects = GOVT_EXAMS[job_role]
        
        col1, col2 = st.columns(2)
        with col1:
            with st.container(border=True):
                st.subheader("Syllabus Checklist")
                st.write("Check the subjects you have already studied:")
                
                # Keep track of checked subjects in session state
                if "studied_subjects" not in st.session_state:
                    st.session_state.studied_subjects = []
                    
                completed_list = []
                for sub in required_subjects:
                    is_checked = st.checkbox(sub, value=(sub in st.session_state.studied_subjects), key=f"sub_{sub}")
                    if is_checked:
                        completed_list.append(sub)
                
                st.session_state.studied_subjects = completed_list
                st.session_state.skills = completed_list # Sync completed list to skills so other modules work
                
        with col2:
            with st.container(border=True):
                st.subheader("Remaining Syllabus (Gap)")
                remaining = [s for s in required_subjects if s not in completed_list]
                if remaining:
                    for rem in remaining:
                        st.markdown(f"- 🔴 **{rem}** (Needs study)")
                else:
                    st.success("🎉 Congratulations! You have completed 100% of the syllabus!")
        return

    st.markdown('<div class="main-title">🔍 Skill Gap Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Identify missing technologies and track your up-skilling progression.</div>', unsafe_allow_html=True)
    
    if not st.session_state.resume_text:
        st.warning("⚠️ Please upload a resume first.")
        return
        
    job_role = st.selectbox("Select Target Job Role", list(JOB_SKILLS.keys()), index=list(JOB_SKILLS.keys()).index(st.session_state.job_role))
    st.session_state.job_role = job_role
    
    missing_skills = get_skill_gap(st.session_state.skills, job_role)
    st.session_state.activities["skill_gap"] = "Just now"
    
    col1, col2 = st.columns(2)
    
    with col1:
        with st.container(border=True):
            st.subheader("Current Skills")
            st.write(st.session_state.skills)
        
        with st.container(border=True):
            st.subheader("Missing Skills")
            if missing_skills:
                for ms in missing_skills:
                    st.markdown(f"- 🔴 **{ms}**")
            else:
                st.success("🎉 You match 100% of required skills!")
        
    with col2:
        with st.container(border=True):
            st.subheader("Recommended Path & Learning Time")
            if missing_skills:
                st.write(f"Estimated timeline to master remaining competencies for **{job_role}**:")
                for idx, ms in enumerate(missing_skills):
                    st.markdown(f"""
                    <div class="roadmap-step">
                        <strong>Phase {idx+1}: Acquire {ms}</strong><br/>
                        <span style="font-size: 0.85rem; color: #06B6D4;">Est: 2-3 Weeks | Progress: 0%</span>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(0.0)
            else:
                st.info("You're fully ready! Practice advanced project modules or mock interviews.")

def render_career_coach_page():
    render_top_navigation()
    st.markdown('<div class="main-title">🤖 AI Career Coach</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Ask your personal AI copilot for immediate career advice, interview insights, or salaries.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2.5])
    
    with col1:
        with st.container(border=True):
            st.subheader("AI Copilot")
            st.markdown("<div style='font-size: 4.5rem; margin: 15px 0;'>🤖</div>", unsafe_allow_html=True)
            st.write("Specialized in salary benchmarking, tech pathways, and project ideas.")
            st.write("---")
            voice_enabled = st.toggle("Enable Voice Feedback", value=False, key="coach_voice_toggle")
            if voice_enabled:
                st.info("🔊 AI responses will be spoken aloud in a female voice.")
                if st.button("🛑 Stop Speaking", key="stop_coach_voice_btn", use_container_width=True):
                    components.html("<script>window.parent.speechSynthesis.cancel();</script>", height=0)
            st.write("")
            st.markdown("**Speak Query (STT):**")
            render_voice_input("ask your career coach", "coach_voice_input")
        
    with col2:
        with st.container(border=True):
            st.subheader("Coach Conversation Chat")

            # Render historical chat
            for chat in st.session_state.chat_history:
                with st.chat_message(chat["role"]):
                    st.markdown(chat["content"])

            # Send query input
            if user_msg := st.chat_input("Ask your Career Coach anything..."):
                # Append user message
                st.session_state.chat_history.append({"role": "user", "content": user_msg})
                with st.chat_message("user"):
                    st.markdown(user_msg)

                # Format messages for Groq API
                groq_messages = [
                    {"role": msg["role"] if msg["role"] == "user" else "assistant", "content": msg["content"]} 
                    for msg in st.session_state.chat_history
                ]
                
                # Fetch AI response
                with st.chat_message("assistant"):
                    with st.spinner("Coach is thinking..."):
                        reply = chat_with_coach(groq_messages)
                        st.markdown(reply)
                        if voice_enabled:
                            speak_text(reply)
                
                st.session_state.chat_history.append({"role": "assistant", "content": reply})

def render_mock_interview_page():
    render_top_navigation()
    st.markdown('<div class="main-title">🎤 AI Mock Interview</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Practice with realistic interview sessions, Voice Interview Mode, and AI Answer Comparison.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        with st.container(border=True):
            st.subheader("Configure Room")
            interview_mode = st.radio(
                "Interview Mode",
                ["🎙️ Full Voice Interview (1-by-1)", "📋 Full Question Sheet"],
                key="mock_interview_mode"
            )
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
            if st.session_state.career_track == "Government Exams":
                categories = ["UPSC Civil Services", "SSC CGL", "Bank PO / Clerk", "NDA / CDS (Defense)", "State PCS"]
            else:
                categories = ["Technical / IT", "Management / MBA", "HR / Behavioral", "Coding / System Design"]
                
            category = st.selectbox("Category", categories)
            if st.session_state.career_track == "Government Exams":
                st.session_state.job_role = category

            generate = st.button("🚀 Start / Generate Interview", use_container_width=True, type="primary")
        
    with col2:
        with st.container(border=True):
            target_role_for_interview = category if st.session_state.career_track == "Government Exams" else st.session_state.job_role

            if interview_mode == "🎙️ Full Voice Interview (1-by-1)":
                st.subheader("🎙️ Full Voice Interview Simulator")
                if generate:
                    with st.spinner("Preparing 5 interactive voice interview questions..."):
                        v_qs = generate_voice_interview_questions(target_role_for_interview, difficulty, category, num_questions=5)
                        st.session_state.voice_interview_questions = v_qs
                        st.session_state.voice_interview_idx = 0
                        st.session_state.voice_interview_feedback = [None] * len(v_qs)
                        st.session_state.activities["interview"] = "Just now"
                        if v_qs:
                            speak_text(v_qs[0])
                    st.rerun()

                v_qs = st.session_state.voice_interview_questions
                if not v_qs:
                    st.info("👈 Choose difficulty & category and click **Start / Generate Interview** to launch Full Voice Interview Mode.")
                else:
                    idx = st.session_state.voice_interview_idx
                    total_v = len(v_qs)
                    st.progress(min(1.0, idx / total_v))

                    if idx >= total_v:
                        st.success("🎉 Voice Interview Complete!")
                        scores = [f["score"] for f in st.session_state.voice_interview_feedback if f is not None]
                        avg = round(sum(scores) / max(1, len(scores)), 1)
                        st.metric("Overall Interview Score", f"{avg} / 10")
                        for qi, q_str in enumerate(v_qs):
                            fb = st.session_state.voice_interview_feedback[qi]
                            sc = fb["score"] if fb else 0
                            with st.expander(f"Q{qi+1}: {q_str[:65]}... ({sc}/10)"):
                                if fb:
                                    st.markdown(f"**📖 Ideal Answer:** {fb.get('ideal_answer', '')}")
                                    st.markdown(f"**💡 Tip:** {fb.get('tips', '')}")
                        if st.button("🔄 Restart Voice Interview", use_container_width=True):
                            st.session_state.voice_interview_idx = 0
                            st.session_state.voice_interview_feedback = [None] * total_v
                            speak_text(v_qs[0])
                            st.rerun()
                    else:
                        cur_q = v_qs[idx]
                        st.markdown(f"**Question {idx+1} of {total_v}** | `{target_role_for_interview}` ({difficulty})")
                        st.markdown(f"#### {cur_q}")

                        vc1, vc2 = st.columns(2)
                        with vc1:
                            if st.button("🔊 Speak Question", key=f"v_speak_{idx}", use_container_width=True):
                                speak_text(cur_q)
                        with vc2:
                            if st.button("🛑 Stop Voice", key=f"v_stop_{idx}", use_container_width=True):
                                components.html("<script>window.parent.speechSynthesis.cancel();</script>", height=0)

                        st.markdown("**Your Answer** *(Type OR Speak via Mic)*:")
                        v_ans = st.text_area("Type or dictate your answer", height=130, placeholder="Type your answer or click Speak Answer...", key=f"voice_int_ans_{idx}")
                        render_voice_input("type your answer or click speak", f"voice_int_mic_{idx}")

                        if st.button("✅ Submit & Compare with Ideal Answer", key=f"v_eval_{idx}", use_container_width=True, type="primary"):
                            with st.spinner("🤖 AI is evaluating & comparing your answer..."):
                                fb = evaluate_interview_answer(target_role_for_interview, category, cur_q, v_ans)
                                st.session_state.voice_interview_feedback[idx] = fb
                                st.session_state.activities["interview"] = "Just now"
                                speak_text(f"You scored {fb.get('score', 0)} out of 10. {fb.get('tips', '')}")
                            st.rerun()

                        fb = st.session_state.voice_interview_feedback[idx]
                        if fb:
                            sc = fb.get("score", 0)
                            sc_color = "#22C55E" if sc >= 7 else "#F59E0B" if sc >= 4 else "#EF4444"
                            st.markdown(f"### Score: <span style='color:{sc_color}'>{sc}/10</span>", unsafe_allow_html=True)
                            if fb.get("strengths"):
                                st.markdown("**✅ Strengths:** " + " | ".join(fb["strengths"]))
                            if fb.get("weaknesses"):
                                st.markdown("**❌ Weaknesses:** " + " | ".join(fb["weaknesses"]))
                            with st.expander("📖 Ideal Model Answer (Comparison)", expanded=True):
                                st.markdown(fb.get("ideal_answer", ""))
                            st.info(f"💡 **Tip:** {fb.get('tips', '')}")

                            if st.button("Next Question →", key=f"v_next_{idx}", use_container_width=True):
                                st.session_state.voice_interview_idx += 1
                                if st.session_state.voice_interview_idx < total_v:
                                    speak_text(v_qs[st.session_state.voice_interview_idx])
                                st.rerun()
            else:
                st.subheader("Interview Board Simulator")
                if generate or 'interview_questions' in st.session_state:
                    if generate:
                        with st.spinner("Generating customized mock interview..."):
                            questions = generate_interview_questions(target_role_for_interview, difficulty, category)
                            st.session_state.interview_questions = questions
                            st.session_state.interview_eval_result = None
                            st.session_state.activities["interview"] = "Just now"
                            speak_text(questions)
                    
                    st.markdown(f"#### Questions Generated for `{target_role_for_interview}` ({difficulty})")
                    st.markdown(f"**Category:** {category}")

                    st.markdown(st.session_state.interview_questions)
                    
                    voice_col1, voice_col2 = st.columns(2)
                    with voice_col1:
                        if st.button("🔊 Listen Questions Again", use_container_width=True):
                            speak_text(st.session_state.interview_questions)
                    with voice_col2:
                        if st.button("🛑 Stop Speaking", use_container_width=True):
                            components.html("<script>window.parent.speechSynthesis.cancel();</script>", height=0)

                    st.markdown("**AI Answer Comparison** *(Type OR Speak your answer)*:")
                    ans_text = st.text_area("Answer Area:", height=140, placeholder="Type your answer here...", key="interview_answer_input")
                    render_voice_input("type your answer here", "interview_answer")
                    
                    if st.button("✅ Submit & Compare with AI", type="primary"):
                        with st.spinner("🤖 AI is evaluating and comparing your answer..."):
                            eval_res = evaluate_interview_answer(target_role_for_interview, category, st.session_state.interview_questions[:1500], ans_text)
                            st.session_state.interview_eval_result = eval_res
                            st.session_state.activities["interview"] = "Just now"
                        st.rerun()

                    if st.session_state.get("interview_eval_result"):
                        ev = st.session_state.interview_eval_result
                        sc = ev.get("score", 0)
                        st.markdown(f"#### 🎯 AI Evaluation Score: **{sc}/10**")
                        if ev.get("strengths"):
                            st.markdown("**✅ Strengths:** " + " | ".join(ev["strengths"]))
                        if ev.get("weaknesses"):
                            st.markdown("**❌ Areas to Improve:** " + " | ".join(ev["weaknesses"]))
                        with st.expander("📖 Ideal Answer Comparison", expanded=True):
                            st.markdown(ev.get("ideal_answer", ""))
                        if ev.get("tips"):
                            st.info(f"💡 **Tip:** {ev['tips']}")
                else:
                    st.info("Select options and click Start / Generate Interview to begin practicing.")

def render_roadmap_page():
    render_top_navigation()
    st.markdown('<div class="main-title">🗺️ Career Roadmap</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Follow your step-by-step career milestones.</div>', unsafe_allow_html=True)
    
    with st.container(border=True):
        st.subheader(f"Path to Master {st.session_state.job_role}")

        if st.button("🤖 Generate Personalized AI Roadmap"):
            with st.spinner(f"Building AI roadmap for {st.session_state.job_role}..."):
                ai_rm = generate_roadmap(st.session_state.job_role, st.session_state.skills, st.session_state.career_track)
                st.session_state.ai_roadmap_content = ai_rm
                st.session_state.activities["roadmap"] = "Just now"
            st.success("Roadmap rebuilt successfully!")
            st.rerun()

        if st.session_state.get("ai_roadmap_content"):
            with st.expander("📋 Your Personalized AI Roadmap", expanded=True):
                st.markdown(st.session_state.ai_roadmap_content)
            st.write("")

        col1, col2, col3, col4 = st.columns(4)

        if st.session_state.career_track == "Government Exams":
            with col1:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #2563EB;">
                    <h4 style="color: #2563EB;">Foundation (Phase 1)</h4>
                    <p><strong>NCERTs & Basic Concepts</strong></p>
                    <ul>
                        <li>Basic reference books</li>
                        <li>Exam syllabus analysis</li>
                        <li>Static GK foundations</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #7C3AED;">
                    <h4 style="color: #7C3AED;">Core Study (Phase 2)</h4>
                    <p><strong>Detailed Subjects</strong></p>
                    <ul>
                        <li>Detailed General Studies (GS)</li>
                        <li>Aptitude & English prep</li>
                        <li>Previous year papers analysis</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #06B6D4;">
                    <h4 style="color: #06B6D4;">Testing (Phase 3)</h4>
                    <p><strong>Mock Exams & Revision</strong></p>
                    <ul>
                        <li>Weekly mock test series</li>
                        <li>Current affairs revision</li>
                        <li>Answer writing / speed practice</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col4:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #22C55E;">
                    <h4 style="color: #22C55E;">Interview (Phase 4)</h4>
                    <p><strong>Personality Test Prep</strong></p>
                    <ul>
                        <li>Situational judgment skills</li>
                        <li>UPSC / Bank Mock panels</li>
                        <li>Ethics & situational awareness</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
        else:
            with col1:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #2563EB;">
                    <h4 style="color: #2563EB;">Beginner (Phase 1)</h4>
                    <p><strong>Foundations</strong></p>
                    <ul>
                        <li>Syntax & Basics</li>
                        <li>Simple scripts</li>
                        <li>Version control</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #7C3AED;">
                    <h4 style="color: #7C3AED;">Intermediate (Phase 2)</h4>
                    <p><strong>Integration</strong></p>
                    <ul>
                        <li>API creation</li>
                        <li>Database schemas</li>
                        <li>Simple layouts</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #06B6D4;">
                    <h4 style="color: #06B6D4;">Advanced (Phase 3)</h4>
                    <p><strong>Architecture</strong></p>
                    <ul>
                        <li>Cloud deployments</li>
                        <li>Docker containers</li>
                        <li>Performance caching</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            with col4:
                st.markdown("""
                <div class="roadmap-step" style="border-left-color: #22C55E;">
                    <h4 style="color: #22C55E;">Expert (Phase 4)</h4>
                    <p><strong>Scale & Design</strong></p>
                    <ul>
                        <li>System design</li>
                        <li>Distributed layers</li>
                        <li>Lead engineering</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)


def render_cover_letter_page():
    render_top_navigation()
    st.markdown('<div class="main-title">📝 Cover Letter</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Create tailored professional cover letters.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        with st.container(border=True):
            st.subheader("Letter Parameters")
            name = st.text_input("Name", value=st.session_state.user_data["name"] if st.session_state.user_data else "Tarun Singh")
            company = st.text_input("Company", placeholder="Google")
            role = st.text_input("Target Role", value=st.session_state.job_role)

            generate = st.button("Generate Letter Content")
        
    with col2:
        with st.container(border=True):
            st.subheader("Preview Document Editor")
            if generate or 'cover_letter_content' in st.session_state:
                st.session_state.activities["cover_letter"] = "Just now"
                if generate:
                    with st.spinner("Writing an exceptional cover letter..."):
                        letter_text = generate_cover_letter(name, role, st.session_state.skills)
                        st.session_state.cover_letter_content = letter_text

                st.text_area("Generated Cover Letter Editor", value=st.session_state.cover_letter_content, height=450)
                st.download_button("📥 Export PDF format", data=st.session_state.cover_letter_content, file_name="Cover_Letter.txt")
            else:
                st.info("Input parameters and click Generate Letter Content.")

def render_resume_builder_page():
    render_top_navigation()
    st.markdown('<div class="main-title">📝 Resume Builder</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Construct a professional, ATS-friendly resume from scratch.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        with st.container(border=True):
            st.subheader("Template Settings")
            template_style = st.selectbox("Select Template Style", ["Minimalist Blue", "Modern Slate", "Elegant Emerald"])
            
            st.subheader("Your Information")
            name = st.text_input("Full Name", value=st.session_state.user_data["name"] if st.session_state.user_data else "")
            email = st.text_input("Email", value=st.session_state.user_data["email"] if st.session_state.user_data else "")
            linkedin = st.text_input("LinkedIn URL", value=st.session_state.user_data.get("linkedin", "") if st.session_state.user_data else "")
            
            st.subheader("Professional Summary")
            summary = st.text_area("Write a short summary about yourself")
            
            st.subheader("Experience & Education")
            experience = st.text_area("Experience (Use bullet points)")
            education = st.text_area("Education", value=f"{st.session_state.user_data.get('college', '')} - {st.session_state.user_data.get('branch', '')}" if st.session_state.user_data else "")
            
            st.subheader("Skills")
            skills_input = st.text_input("Comma separated skills", value=", ".join(st.session_state.skills) if st.session_state.skills else "")
            
            generate = st.button("Generate Resume Template")
            
    with col2:
        with st.container(border=True):
            st.subheader("Resume Preview")
            if generate:
                # Build three structurally distinct templates
                if template_style == "Minimalist Blue":
                    resume_html = f"""
                    <div style="font-family: 'Inter', sans-serif; color: #1e293b; background: #ffffff; padding: 35px; border-radius: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); border-top: 6px solid #1e3a8a;">
                        <h1 style="margin: 0 0 5px 0; color: #1e3a8a; font-size: 2.1rem; font-family: 'Poppins', sans-serif; font-weight: 700;">{name}</h1>
                        <p style="margin: 0 0 20px 0; color: #64748b; font-size: 0.9rem; border-bottom: 2px solid #1e3a8a; padding-bottom: 8px;">📧 {email} | 🔗 {linkedin}</p>
                        
                        <h3 style="color: #1e3a8a; font-size: 1.1rem; margin-top: 15px; text-transform: uppercase; letter-spacing: 0.5px;">Summary</h3>
                        <p style="font-size: 0.92rem; line-height: 1.6; color: #334155;">{summary}</p>
                        
                        <h3 style="color: #1e3a8a; font-size: 1.1rem; margin-top: 20px; text-transform: uppercase; letter-spacing: 0.5px;">Experience</h3>
                        <p style="white-space: pre-wrap; font-size: 0.92rem; line-height: 1.6; color: #334155;">{experience}</p>
                        
                        <h3 style="color: #1e3a8a; font-size: 1.1rem; margin-top: 20px; text-transform: uppercase; letter-spacing: 0.5px;">Education</h3>
                        <p style="white-space: pre-wrap; font-size: 0.92rem; line-height: 1.6; color: #334155;">{education}</p>
                        
                        <h3 style="color: #1e3a8a; font-size: 1.1rem; margin-top: 20px; text-transform: uppercase; letter-spacing: 0.5px;">Skills</h3>
                        <p style="font-size: 0.92rem; line-height: 1.6; color: #334155;">{skills_input}</p>
                    </div>
                    """
                elif template_style == "Modern Slate":
                    # Two Column Layout
                    resume_html = f"""
                    <div style="font-family: 'Inter', sans-serif; color: #1e293b; background: #ffffff; border-radius: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); display: flex; min-height: 600px; border: 1px solid #e2e8f0;">
                        <!-- Left Sidebar -->
                        <div style="width: 35%; background: #334155; color: #ffffff; padding: 30px 20px; border-top-left-radius: 8px; border-bottom-left-radius: 8px;">
                            <h2 style="margin: 0 0 5px 0; font-size: 1.6rem; font-family: 'Poppins'; color: #ffffff; font-weight:700;">{name}</h2>
                            <p style="font-size: 0.8rem; color: #cbd5e1; margin-bottom: 25px; line-height: 1.4;">📧 {email}<br/>🔗 {linkedin}</p>
                            
                            <h4 style="color: #38bdf8; border-bottom: 1px solid #475569; padding-bottom: 5px; text-transform: uppercase; font-size: 0.9rem; letter-spacing: 0.5px; margin-top: 20px;">Skills</h4>
                            <p style="font-size: 0.85rem; line-height: 1.5; color: #e2e8f0; white-space: pre-wrap;">{skills_input}</p>
                        </div>
                        <!-- Right Main Column -->
                        <div style="width: 65%; padding: 30px; background: #ffffff; border-top-right-radius: 8px; border-bottom-right-radius: 8px;">
                            <h3 style="color: #334155; font-size: 1.1rem; border-bottom: 2px solid #334155; padding-bottom: 4px; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 0;">Professional Summary</h3>
                            <p style="font-size: 0.9rem; line-height: 1.6; color: #334155; margin-bottom: 20px;">{summary}</p>
                            
                            <h3 style="color: #334155; font-size: 1.1rem; border-bottom: 2px solid #334155; padding-bottom: 4px; text-transform: uppercase; letter-spacing: 0.5px;">Experience</h3>
                            <p style="white-space: pre-wrap; font-size: 0.9rem; line-height: 1.6; color: #334155; margin-bottom: 20px;">{experience}</p>
                            
                            <h3 style="color: #334155; font-size: 1.1rem; border-bottom: 2px solid #334155; padding-bottom: 4px; text-transform: uppercase; letter-spacing: 0.5px;">Education</h3>
                            <p style="white-space: pre-wrap; font-size: 0.9rem; line-height: 1.6; color: #334155;">{education}</p>
                        </div>
                    </div>
                    """
                else:  # Elegant Emerald
                    # Centered serif layout
                    resume_html = f"""
                    <div style="font-family: Georgia, serif; color: #111827; background: #ffffff; padding: 40px; border-radius: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); border: 2px solid #064e3b; text-align: center;">
                        <h1 style="margin: 0 0 5px 0; color: #064e3b; font-size: 2.2rem; font-family: Georgia, serif; font-weight: 400; letter-spacing: 1px;">{name}</h1>
                        <p style="margin: 0 0 25px 0; color: #4b5563; font-size: 0.85rem; border-bottom: 1px double #059669; padding-bottom: 10px; font-style: italic;">📧 {email} &nbsp;|&nbsp; 🔗 {linkedin}</p>
                        
                        <div style="text-align: left;">
                            <h3 style="color: #064e3b; font-size: 1rem; border-bottom: 1px solid #064e3b; padding-bottom: 3px; text-transform: uppercase; font-family: Georgia, serif;">Summary</h3>
                            <p style="font-size: 0.9rem; line-height: 1.6; color: #1f2937; margin-bottom: 20px;">{summary}</p>
                            
                            <h3 style="color: #064e3b; font-size: 1rem; border-bottom: 1px solid #064e3b; padding-bottom: 3px; text-transform: uppercase; font-family: Georgia, serif;">Experience</h3>
                            <p style="white-space: pre-wrap; font-size: 0.9rem; line-height: 1.6; color: #1f2937; margin-bottom: 20px;">{experience}</p>
                            
                            <h3 style="color: #064e3b; font-size: 1rem; border-bottom: 1px solid #064e3b; padding-bottom: 3px; text-transform: uppercase; font-family: Georgia, serif;">Education</h3>
                            <p style="white-space: pre-wrap; font-size: 0.9rem; line-height: 1.6; color: #1f2937; margin-bottom: 20px;">{education}</p>
                            
                            <h3 style="color: #064e3b; font-size: 1rem; border-bottom: 1px solid #064e3b; padding-bottom: 3px; text-transform: uppercase; font-family: Georgia, serif;">Skills</h3>
                            <p style="font-size: 0.9rem; line-height: 1.6; color: #1f2937;">{skills_input}</p>
                        </div>
                    </div>
                    """
                st.markdown(resume_html, unsafe_allow_html=True)
                st.write("")
                st.download_button("Download HTML Resume", data=resume_html, file_name=f"resume_{template_style.lower().replace(' ', '_')}.html", mime="text/html")
            else:
                st.info("Fill out the details on the left and click Generate.")

def render_resume_feedback_page():
    render_top_navigation()
    st.markdown('<div class="main-title">💬 Resume Feedback</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Complete audit of strengths, weaknesses, and structural critiques.</div>', unsafe_allow_html=True)
    
    if not st.session_state.resume_text:
        st.warning("⚠️ Please upload your resume first.")
        return
        
    col1, col2 = st.columns([1, 2])
    
    with col1:
        with st.container(border=True):
            st.subheader("Resume Quality Score")
            st.markdown("""
            <div style="font-size: 5rem; color: #22C55E; font-family: 'Poppins', sans-serif;">84</div>
            <p style="color: #94A3B8; font-size: 1rem;">POINTS / 100</p>
            """, unsafe_allow_html=True)
        
    with col2:
        with st.container(border=True):
            st.subheader("Critiques List")
            st.markdown("""
            ### ✅ Strengths
            - **Format Integrity:** Clean spacing, default font sizes are consistent.
            - **Core Info:** Email and LinkedIn contact links parsed successfully.

            ### ⚠️ Weaknesses
            - **Lack of Quantitative Results:** Achievements need metric statistics.
            - **Excessive Length:** Keep experience listings concise.

            ### 🛠️ Improvement Actions Checklist
            - [ ] Add numeric statistics (e.g. 'Reduced search latency by 15%')
            - [ ] Shorten description lines
            """)

def render_job_match_page():
    render_top_navigation()
    st.markdown('<div class="main-title">⚡ Job Match</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Compare a target Job Description (JD) to your parsed resume details.</div>', unsafe_allow_html=True)
    
    if not st.session_state.resume_text:
        st.warning("⚠️ Please upload your resume first.")
        return
        
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        with st.container(border=True):
            st.subheader("Paste Job Description")
            jd = st.text_area("Job Description text:", height=200, placeholder="We are seeking a developer with skills in Python, Git, SQL...")

            analyze = st.button("Check Match Score")
        
    with col2:
        with st.container(border=True):
            st.subheader("Compatibility Analysis")
            if analyze and jd.strip():
                matched_count = 0
                jd_lower = jd.lower()
                for s in st.session_state.skills:
                    if s.lower() in jd_lower:
                        matched_count += 1
                total_skills = len(st.session_state.skills)
                score = int((matched_count / max(1, total_skills)) * 100)

                st.metric("Compatibility Match Rating", f"{score}%")
                st.progress(score / 100)

                st.write(f"Matches found: **{matched_count}** of **{total_skills}** resume skills.")
            else:
                st.info("Paste a Job Description and click Check Match Score.")

def render_courses_page():
    render_top_navigation()
    is_govt = st.session_state.career_track == "Government Exams"
    track_key = "govt" if is_govt else "tech"
    all_roles = get_all_roles(track_key)

    page_title = "📚 Study Materials & Resources" if is_govt else "🎓 Courses & Recommendations"
    page_subtitle = "Select your target Government exam to view recommended courses and reference books." if is_govt else "Click a job role to see personalized courses, certifications, and projects."
    role_header = "🎯 Select Target Government Exam" if is_govt else "🎯 Select Target Role / Technology"

    st.markdown(f'<div class="main-title">{page_title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">{page_subtitle}</div>', unsafe_allow_html=True)

    # Role selector grid
    st.markdown(f"### {role_header}")
    
    if "selected_course_role" not in st.session_state or st.session_state.selected_course_role not in all_roles:
        st.session_state.selected_course_role = all_roles[0]
    
    # Render role buttons in rows of 4
    for i in range(0, len(all_roles), 4):
        cols = st.columns(4)
        for j in range(4):
            idx = i + j
            if idx < len(all_roles):
                role = all_roles[idx]
                is_selected = st.session_state.selected_course_role == role
                btn_style = "primary" if is_selected else "secondary"
                with cols[j]:
                    if st.button(f"{'✅ ' if is_selected else ''}{role}", key=f"role_btn_{idx}", use_container_width=True, type=btn_style):
                        st.session_state.selected_course_role = role
                        st.rerun()

    st.markdown("---")
    
    role = st.session_state.selected_course_role
    recs = get_recommendations(role, track_key)
    
    st.markdown(f"### 📚 Recommendations for: **{role}**")
    
    if is_govt:
        tabs = st.tabs(["📖 Foundation Courses", "📚 Standard Reference Books"])
        with tabs[0]:
            courses = recs.get("courses", [])
            if courses:
                for c in courses:
                    free_badge = "🆓 Free" if c.get("free") else "💳 Paid"
                    st.markdown(f"""
                    <div style="background: rgba(37,99,235,0.08); border: 1px solid rgba(37,99,235,0.2); border-radius: 12px; padding: 15px; margin-bottom: 12px;">
                        <strong style="color:#60A5FA;">📚 {c['name']}</strong><br/>
                        <span style="font-size:0.85rem; color:#94A3B8;">Platform: {c['platform']} | {free_badge}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    st.link_button(f"Start: {c['name'][:35]}...", c.get("link", "#"))
            else:
                st.info("No courses data for this exam yet.")
        with tabs[1]:
            books = recs.get("books", [])
            if books:
                for b in books:
                    st.markdown(f"""
                    <div style="background: rgba(34,197,94,0.06); border: 1px solid rgba(34,197,94,0.15); border-radius: 12px; padding: 15px; margin-bottom: 12px;">
                        <strong style="color:#4ADE80;">📖 {b['name']}</strong><br/>
                        <span style="font-size:0.85rem; color:#94A3B8;">Subject / Topic: {b.get('topic','')}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No reference books listed for this exam.")
    else:
        tabs = st.tabs(["📖 Courses", "🏅 Certifications", "🔬 Projects"])
        with tabs[0]:
            courses = recs.get("courses", [])
            if courses:
                for c in courses:
                    free_badge = "🆓 Free" if c.get("free") else "💳 Paid"
                    st.markdown(f"""
                    <div style="background: rgba(37,99,235,0.08); border: 1px solid rgba(37,99,235,0.2); border-radius: 12px; padding: 15px; margin-bottom: 12px;">
                        <strong style="color:#60A5FA;">📚 {c['name']}</strong><br/>
                        <span style="font-size:0.85rem; color:#94A3B8;">Platform: {c['platform']} | {free_badge}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    st.link_button(f"Start: {c['name'][:35]}...", c.get("link", "#"))
            else:
                st.info("No courses data for this role yet.")

        with tabs[1]:
            certs = recs.get("certifications", [])
            if certs:
                for cert in certs:
                    st.markdown(f"""
                    <div style="background: rgba(124,58,237,0.08); border: 1px solid rgba(124,58,237,0.2); border-radius: 12px; padding: 15px; margin-bottom: 12px;">
                        <strong style="color:#A78BFA;">🏅 {cert['name']}</strong><br/>
                        <span style="font-size:0.85rem; color:#94A3B8;">Platform: {cert['platform']}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    st.link_button(f"Get Certified: {cert['name'][:30]}...", cert.get("link", "#"))
            else:
                st.info("No certifications listed for this role.")

        with tabs[2]:
            projects = recs.get("projects", [])
            if projects:
                diff_colors = {"Easy": "#22C55E", "Medium": "#F59E0B", "Advanced": "#EF4444"}
                for p in projects:
                    color = diff_colors.get(p.get("difficulty", "Medium"), "#94A3B8")
                    st.markdown(f"""
                    <div style="background: rgba(34,197,94,0.06); border: 1px solid rgba(34,197,94,0.15); border-radius: 12px; padding: 15px; margin-bottom: 12px;">
                        <strong style="color:#4ADE80;">🔬 {p['name']}</strong>
                        <span style="float:right; font-size:0.78rem; color:{color}; font-weight:600;">{p.get('difficulty','')}</span><br/>
                        <span style="font-size:0.85rem; color:#94A3B8;">{p.get('desc','')}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No project recommendations yet.")



def render_progress_tracker_page():
    render_top_navigation()
    st.markdown('<div class="main-title">📈 Progress Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Track your career milestones and study metrics dynamically.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        with st.container(border=True):
            st.subheader("Interactive Milestones Graph")

            if st.session_state.career_track == "Government Exams":
                req_subjects = GOVT_EXAMS.get(st.session_state.job_role, [])
                studied = len(st.session_state.get("studied_subjects", []))
                completion_pct = int((studied / max(1, len(req_subjects))) * 100)
                
                scan_val = 100
                ncert_val = 100 if studied >= 1 else 0
                cov_val = completion_pct
                mock_val = 100 if st.session_state.activities["interview"] != "No attempts" else 0
                roadmap_val = 100 if st.session_state.activities["roadmap"] != "No attempts" else 0
                
                chart_data = pd.DataFrame({
                    "Milestone Step": ["Syllabus Scanned", "NCERT Basics", "Syllabus Coverage", "First Mock Exam", "Roadmap Built"],
                    "Target Accomplished (%)": [scan_val, ncert_val, cov_val, mock_val, roadmap_val]
                })
            else:
                resume_val = 100 if st.session_state.resume_text else 0
                mock_val = 100 if st.session_state.activities["interview"] != "No attempts" else 0
                leetcode_user = st.session_state.user_data.get("leetcode_username", "") if st.session_state.user_data else ""
                leetcode_val = 100 if leetcode_user else 0
                
                chart_data = pd.DataFrame({
                    "Milestone Step": ["Profile Init", "Resume Parsed", "ATS Audit", "Mock Interview", "LeetCode Linked"],
                    "Target Accomplished (%)": [100, resume_val, resume_val, mock_val, leetcode_val]
                })
            st.line_chart(chart_data.set_index("Milestone Step"))
        
    with col2:
        with st.container(border=True):
            st.subheader("Goal Checklist Status")
            if st.session_state.career_track == "Government Exams":
                req_subjects = GOVT_EXAMS.get(st.session_state.job_role, [])
                studied = len(st.session_state.get("studied_subjects", []))
                ncert_checked = "x" if studied >= 1 else " "
                mock_checked = "x" if st.session_state.activities["interview"] != "No attempts" else " "
                roadmap_checked = "x" if st.session_state.activities["roadmap"] != "No attempts" else " "
                
                st.markdown(f"""
                - [x] Select target Government exam
                - [x] Scan core exam syllabus
                - [{ncert_checked}] Read basic reference NCERTs (Check studied subjects)
                - [{mock_checked}] Practice daily government mock tests
                - [{roadmap_checked}] Build dynamic prep roadmap
                """)
            else:
                resume_checked = "x" if st.session_state.resume_text else " "
                mock_checked = "x" if st.session_state.activities["interview"] != "No attempts" else " "
                leetcode_user = st.session_state.user_data.get("leetcode_username", "") if st.session_state.user_data else ""
                lc_checked = "x" if leetcode_user else " "
                
                st.markdown(f"""
                - [x] Create SkillSync Profile
                - [{resume_checked}] Upload initial Resume PDF
                - [{resume_checked}] Verify ATS rating criteria
                - [{mock_checked}] Complete mock interview simulator
                - [{lc_checked}] Connect LeetCode profile
                """)

    st.write("")
    with st.container(border=True):
        st.subheader("📄 Export Progress Report (PDF)")
        user_id = st.session_state.user_data.get("id", 0) if st.session_state.user_data else 0
        user_name = st.session_state.user_data.get("name", "User") if st.session_state.user_data else "User"
        is_govt = st.session_state.career_track == "Government Exams"
        track_key = "govt" if is_govt else "tech"
        readiness = get_readiness_score(user_id) if user_id > 0 else 0
        quiz_hist = get_quiz_history(user_id, track_key) if user_id > 0 else []
        lang_prog = {}
        if user_id > 0 and not is_govt:
            for lg in ["C", "C++", "Python", "Java", "JavaScript", "SQL", "Data Structures"]:
                p = get_language_progress(user_id, lg)
                if p:
                    lang_prog[lg] = p
        current_skills = st.session_state.get("studied_subjects", []) if is_govt else st.session_state.skills
        missing = get_skill_gap(current_skills, st.session_state.job_role)
        pdf_bytes = generate_progress_pdf(
            user_name=user_name,
            track=track_key,
            readiness_score=readiness,
            quiz_history=quiz_hist,
            lang_progress=lang_prog,
            skills=current_skills,
            missing_skills=missing
        )
        st.write(f"**AI Readiness Score:** {readiness}% | **Quizzes Completed:** {len(quiz_hist)} topics")
        st.download_button(
            "📥 Download Progress Report (PDF)",
            data=pdf_bytes,
            file_name=f"SkillSync_{user_name.replace(' ', '_')}_Progress_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

def render_achievements_page():
    render_top_navigation()
    st.markdown('<div class="main-title">🏆 Achievements & Badges</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Explore virtual achievement badges and XP reward milestones.</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    if st.session_state.career_track == "Government Exams":
        with col1:
            st.markdown("""
            <div class="glass-container" style="text-align: center; min-height: 220px;">
                <div style="font-size: 3.5rem; margin-bottom: 10px;">🥇</div>
                <h4 style="margin: 0;">Syllabus Scholar</h4>
                <p style="font-size: 0.82rem; color: #94A3B8; margin-top: 8px;">Earned for successfully checking off and covering at least 1 core syllabus subject.</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown("""
            <div class="glass-container" style="text-align: center; min-height: 220px;">
                <div style="font-size: 3.5rem; margin-bottom: 10px;">🏅</div>
                <h4 style="margin: 0;">Officer Mindset</h4>
                <p style="font-size: 0.82rem; color: #94A3B8; margin-top: 8px;">Earned for practicing the Government (UPSC/SSC) dynamic mock interview room.</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            st.markdown("""
            <div class="glass-container" style="text-align: center; min-height: 220px;">
                <div style="font-size: 3.5rem; margin-bottom: 10px;">🎖️</div>
                <h4 style="margin: 0;">Polity Master</h4>
                <p style="font-size: 0.82rem; color: #94A3B8; margin-top: 8px;">Earned for reviewing current affairs modules and completing daily recommended GS classes.</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        with col1:
            st.markdown("""
            <div class="glass-container" style="text-align: center; min-height: 220px;">
                <div style="font-size: 3.5rem; margin-bottom: 10px;">🥇</div>
                <h4 style="margin: 0;">Resume Guru</h4>
                <p style="font-size: 0.82rem; color: #94A3B8; margin-top: 8px;">Earned for uploading a resume that achieves over 80% matching rating on initial parsing diagnostics.</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown("""
            <div class="glass-container" style="text-align: center; min-height: 220px;">
                <div style="font-size: 3.5rem; margin-bottom: 10px;">🏅</div>
                <h4 style="margin: 0;">Interview Champ</h4>
                <p style="font-size: 0.82rem; color: #94A3B8; margin-top: 8px;">Earned for successfully generating questions and practicing answers in mock interview simulators.</p>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            st.markdown("""
            <div class="glass-container" style="text-align: center; min-height: 220px;">
                <div style="font-size: 3.5rem; margin-bottom: 10px;">🎖️</div>
                <h4 style="margin: 0;">Coding Achiever</h4>
                <p style="font-size: 0.82rem; color: #94A3B8; margin-top: 8px;">Earned for completing LeetCode challenges and mastering recommended technical courses.</p>
            </div>
            """, unsafe_allow_html=True)

def render_profile_page():
    render_top_navigation()
    st.markdown('<div class="main-title">👤 Profile</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Review your registered user credentials and achievements.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    user = st.session_state.user_data if st.session_state.user_data else {"name": "Tarun Singh", "email": "tarun@skillsync.ai", "college": "SkillSync Institute", "branch": "Computer Science", "grad_year": "2027", "id": 1}
    is_demo = user and user["email"] == "tarun@skillsync.ai"
    
    with col1:
        with st.container(border=True):
            import os
            custom_avatar_path = f"assets/{user['id']}_avatar.jpg"
            if os.path.exists(custom_avatar_path):
                avatar_b64 = get_base64_image(custom_avatar_path)
                st.markdown(f'<div style="text-align: center;"><img src="{avatar_b64}" style="width: 100px; height: 100px; border-radius: 50%; border: 3px solid #2563EB; object-fit: cover; margin-bottom: 15px;" /></div>', unsafe_allow_html=True)
            elif is_demo:
                avatar_b64 = get_base64_image("assets/tarun_avatar.jpg")
                if avatar_b64:
                    st.markdown(f'<div style="text-align: center;"><img src="{avatar_b64}" style="width: 100px; height: 100px; border-radius: 50%; border: 3px solid #2563EB; object-fit: cover; margin-bottom: 15px;" /></div>', unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="width: 100px; height: 100px; border-radius: 50%; background: linear-gradient(135deg, #2563EB, #7C3AED); margin: 0 auto 20px; display: flex; align-items: center; justify-content: center; font-size: 2.5rem; font-weight: 800; color: white;">
                    {user['name'][0].upper()}
                </div>
                """, unsafe_allow_html=True)
            
            st.subheader(user["name"])
            st.write(f"📧 {user['email']}")
            
            new_avatar = st.file_uploader("Upload New Profile Photo", type=["jpg", "png", "jpeg"])
            if new_avatar:
                if user.get("id", 0) > 0:
                    with open(custom_avatar_path, "wb") as f:
                        f.write(new_avatar.getbuffer())
                    st.success("Profile photo updated!")
                    st.rerun()
                else:
                    st.warning("Register or login to save a profile photo.")
        
    with col2:
        with st.container(border=True):
            st.subheader("Personal Information")
            st.write(f"🎓 **College:** {user['college'] or 'Not set'}")
            st.write(f"🔬 **Branch:** {user['branch'] or 'Not set'}")
            st.write(f"📅 **Graduation Year:** {user['grad_year'] or 'Not set'}")
            
            # Dynamic Readiness Score for both tracks
            uid = user.get("id", 0)
            if st.session_state.career_track == "Government Exams":
                req_subjects = GOVT_EXAMS.get(st.session_state.job_role, [])
                studied = len(st.session_state.get("studied_subjects", []))
                syllabus_pct = int((studied / max(1, len(req_subjects))) * 100)
                ai_ready = get_readiness_score(uid) if uid > 0 else 0
                real_score = ai_ready if ai_ready > 0 else syllabus_pct
            else:
                req_skills = JOB_SKILLS.get(st.session_state.job_role, [])
                ai_ready = get_readiness_score(uid) if uid > 0 else 0
                if req_skills and st.session_state.resume_text:
                    ms_skills = get_skill_gap(st.session_state.skills, st.session_state.job_role)
                    ats_pct = int(((len(req_skills) - len(ms_skills)) / len(req_skills)) * 100)
                    real_score = max(ai_ready, ats_pct)
                else:
                    real_score = ai_ready
            st.write(f"🏆 **Career Readiness Score:** {real_score}%")
            
        with st.container(border=True):
            st.subheader("Professional Links")
            l_in = st.text_input("LinkedIn URL", value=user.get("linkedin", ""))
            
            if st.session_state.career_track != "Government Exams":
                g_hub = st.text_input("GitHub URL", value=user.get("github", ""))
                port = st.text_input("Portfolio Website", value=user.get("portfolio", ""))
            else:
                g_hub = user.get("github", "")
                port = user.get("portfolio", "")
            
            if st.button("Save Profile Links", use_container_width=True):
                if user.get("id", 0) > 0:
                    import sqlite3
                    conn = sqlite3.connect("database/users.db")
                    conn.execute("UPDATE users SET linkedin=?, github=?, portfolio=? WHERE id=?", (l_in, g_hub, port, user['id']))
                    conn.commit()
                    conn.close()
                    st.session_state.user_data["linkedin"] = l_in
                    st.session_state.user_data["github"] = g_hub
                    st.session_state.user_data["portfolio"] = port
                    
                    import os, json
                    if os.path.exists("auth.json"):
                        with open("auth.json", "w") as f:
                            json.dump(st.session_state.user_data, f)
                            
                    st.success("Professional links updated successfully!")
                    st.rerun()
                else:
                    st.warning("Register or login to save your profile links.")

def render_settings_page():
    render_top_navigation()
    st.markdown('<div class="main-title">⚙️ Settings</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Configure settings and security options.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        with st.container(border=True):
            st.subheader("Preferences")
            dark_mode = st.toggle("Dark Mode Active", value=st.session_state.get('dark_mode', True))
            if dark_mode != st.session_state.get('dark_mode', True):
                st.session_state.dark_mode = dark_mode
                st.rerun()
            st.toggle("Email Notifications Active", value=True)
        
        with st.container(border=True):
            st.subheader("Change Password")
            old_pw = st.text_input("Current Password", type="password", key="s_old")
            new_pw = st.text_input("New Password", type="password", key="s_new")
            if st.button("Update Account Password"):
                uid = st.session_state.user_data.get("id", 0) if st.session_state.user_data else 0
                if uid <= 0:
                    st.warning("Please login with a registered account to change password.")
                elif not old_pw or not new_pw:
                    st.error("Please enter both current and new password.")
                elif len(new_pw) < 4:
                    st.error("New password must be at least 4 characters.")
                else:
                    ok, msg = update_user_password(uid, old_pw, new_pw)
                    if ok:
                        st.success(f"✅ {msg}")
                    else:
                        st.error(f"❌ {msg}")
        
    with col2:
        with st.container(border=True):
            st.subheader("Platform Info")
            st.write("🚀 **SkillSync AI Version:** 2.1.0")
            st.write("⚙️ **Optimized For:** Corporate Careers & Govt Exams Preparation")
            st.write("🔒 **Data Privacy:** Your profile data and saved credentials are encrypted locally.")


# ==========================================
# TRACK SELECTION PAGE
# ==========================================

def render_track_selection():
    col_l, col_m, col_r = st.columns([1, 2.5, 1])
    with col_m:
        user_name = st.session_state.user_data["name"] if st.session_state.user_data else "User"
        st.markdown(f"""
        <div style="text-align:center; padding: 30px 0 15px 0;">
            <div style="font-size:3rem;">🚀</div>
            <h2 style="font-family:'Poppins'; margin:8px 0;">Welcome, {user_name}!</h2>
            <p style="color:#94A3B8; font-size:1rem;">What are you preparing for? Choose your track to get a personalized dashboard.</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            with st.container(border=True):
                st.markdown("""
                <div style="text-align:center; padding:20px 0;">
                    <div style="font-size:3.5rem;">🖥️</div>
                    <h3 style="color:#60A5FA; margin:10px 0;">IT & Corporate</h3>
                    <p style="color:#94A3B8; font-size:0.9rem;">Software Engineering, Data Science, AI/ML, Web Dev, Cloud, and more.</p>
                    <p style="color:#94A3B8; font-size:0.85rem;">✅ Resume Analysis<br/>✅ Technical Interviews<br/>✅ Language Tests<br/>✅ LeetCode Tracker</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button("🖥️ Choose IT & Corporate", use_container_width=True, type="primary"):
                    st.session_state.career_track = "Corporate & Tech"
                    st.session_state.job_role = "Data Scientist"
                    st.session_state.user_track_selected = True
                    if st.session_state.user_data and st.session_state.user_data.get("id", 0) > 0:
                        save_user_track(st.session_state.user_data["id"], "Corporate & Tech")
                    st.session_state.page = "Dashboard"
                    st.rerun()
        with col2:
            with st.container(border=True):
                st.markdown("""
                <div style="text-align:center; padding:20px 0;">
                    <div style="font-size:3.5rem;">📚</div>
                    <h3 style="color:#A78BFA; margin:10px 0;">Government Exams</h3>
                    <p style="color:#94A3B8; font-size:0.9rem;">UPSC Civil Services, SSC CGL, Bank PO, NDA, State PCS, and more.</p>
                    <p style="color:#94A3B8; font-size:0.85rem;">✅ Syllabus Tracker<br/>✅ Topic-wise Quiz<br/>✅ Mock Interview<br/>✅ Study Roadmap</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button("📚 Choose Government Exams", use_container_width=True, type="primary"):
                    st.session_state.career_track = "Government Exams"
                    st.session_state.job_role = "UPSC Civil Services"
                    st.session_state.user_track_selected = True
                    if st.session_state.user_data and st.session_state.user_data.get("id", 0) > 0:
                        save_user_track(st.session_state.user_data["id"], "Government Exams")
                    st.session_state.page = "Dashboard"
                    st.rerun()

# ==========================================
# LANGUAGE TEST PAGE
# ==========================================

def render_language_test_page():
    render_top_navigation()
    st.markdown('<div class="main-title">🧪 Language Mastery Test</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Test your programming language skills across 3 levels. See if you are Company Ready!</div>', unsafe_allow_html=True)

    user_id = st.session_state.user_data.get("id", 0) if st.session_state.user_data else 0

    # Step 1: Language selection
    if not st.session_state.lang_test_language:
        st.markdown("### 📌 Step 1: Select Programming Language")
        lang_list = list(LANGUAGES.keys())
        lang_icons = {"C": "©️", "C++": "⚡", "Python": "🐍", "Java": "☕", "JavaScript": "🌐", "SQL": "🗄️", "Data Structures": "🏗️"}
        
        for i in range(0, len(lang_list), 4):
            cols = st.columns(4)
            for j in range(4):
                if i + j < len(lang_list):
                    lang = lang_list[i + j]
                    with cols[j]:
                        with st.container(border=True):
                            st.markdown(f"""
                            <div style="text-align:center; padding:15px 5px;">
                                <div style="font-size:2.5rem;">{lang_icons.get(lang,'💻')}</div>
                                <div class="theme-strong" style="font-weight:700; margin:8px 0;">{lang}</div>
                                <div style="font-size:0.78rem; color:#94A3B8;">{len(LANGUAGES[lang])} Topics</div>
                            </div>
                            """, unsafe_allow_html=True)
                            if st.button(f"Test {lang}", key=f"lang_{lang}", use_container_width=True):
                                st.session_state.lang_test_language = lang
                                st.session_state.lang_test_level = None
                                st.session_state.lang_test_questions = []
                                st.session_state.lang_test_current_q = 0
                                st.session_state.lang_test_scores = {}
                                st.session_state.lang_test_answers = []
                                st.session_state.lang_test_feedback = []
                                st.rerun()
        
        # Show past progress if any
        if user_id > 0:
            st.markdown("---")
            st.markdown("### 📊 Your Test History")
            all_progress = {}
            for lang in lang_list:
                prog = get_language_progress(user_id, lang)
                if prog:
                    all_progress[lang] = prog
            if all_progress:
                for lang, levels in all_progress.items():
                    overall = sum(levels.values()) / max(1, len(levels))
                    pct = int((overall / 10) * 100)
                    color = "#22C55E" if pct >= 70 else "#F59E0B" if pct >= 50 else "#EF4444"
                    st.markdown(f"""
                    <div style="display:flex; align-items:center; gap:15px; padding:10px; background:rgba(255,255,255,0.03); border-radius:8px; margin-bottom:8px;">
                        <span class="theme-strong" style="font-weight:700; min-width:130px;">{lang}</span>
                        <div style="flex:1; background:rgba(255,255,255,0.1); border-radius:10px; height:10px;">
                            <div style="width:{pct}%; background:{color}; border-radius:10px; height:100%;"></div>
                        </div>
                        <span style="color:{color}; font-weight:700; min-width:50px;">{pct}%</span>
                        <span style="color:#94A3B8; font-size:0.8rem;">{' | '.join([f'{l}: {s}/10' for l,s in levels.items()])}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No test history yet. Start your first test above!")
        return

    lang = st.session_state.lang_test_language

    # Step 2: Level selection
    if not st.session_state.lang_test_level:
        st.markdown(f"### 📌 Step 2: Choose Difficulty Level for **{lang}**")
        
        if st.button("← Back to Language Selection"):
            st.session_state.lang_test_language = None
            st.rerun()
        
        st.write("")
        level_colors = {"Easy": "#22C55E", "Medium": "#F59E0B", "Advanced": "#EF4444"}
        level_icons = {"Easy": "🟢", "Medium": "🟡", "Advanced": "🔴"}
        
        l_col1, l_col2, l_col3 = st.columns(3)
        for col, (level, config) in zip([l_col1, l_col2, l_col3], LEVEL_CONFIG.items()):
            color = level_colors[level]
            icon = level_icons[level]
            with col:
                with st.container(border=True):
                    st.markdown(f"""
                    <div style="text-align:center; padding:20px 10px;">
                        <div style="font-size:2.5rem;">{icon}</div>
                        <h3 style="color:{color}; margin:10px 0;">{level}</h3>
                        <p style="color:#94A3B8; font-size:0.85rem;">{config['desc']}</p>
                        <p class="theme-subtext" style="font-size:0.8rem;">Pass mark: {config['pass_score']}%</p>
                        <p class="theme-subtext" style="font-size:0.8rem;">5 Questions</p>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"Start {level}", key=f"level_{level}", use_container_width=True):
                        st.session_state.lang_test_level = level
                        st.session_state.lang_test_questions = []
                        st.session_state.lang_test_current_q = 0
                        st.session_state.lang_test_answers = []
                        st.session_state.lang_test_feedback = []
                        st.session_state.lang_test_saved = False
                        st.rerun()
        return

    level = st.session_state.lang_test_level

    # Step 3: Generate questions if not done
    if not st.session_state.lang_test_questions:
        with st.spinner(f"🤖 Generating {level} questions for {lang}..."):
            questions = generate_language_questions(lang, level, num_questions=5)
            st.session_state.lang_test_questions = questions
            st.session_state.lang_test_current_q = 0
            st.session_state.lang_test_answers = [""] * len(questions)
            st.session_state.lang_test_feedback = [None] * len(questions)
            st.session_state.lang_test_saved = False
        st.rerun()

    questions = st.session_state.lang_test_questions
    current_q = st.session_state.lang_test_current_q
    total_q = len(questions)

    # Header
    level_colors = {"Easy": "#22C55E", "Medium": "#F59E0B", "Advanced": "#EF4444"}
    color = level_colors.get(level, "#60A5FA")
    
    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:15px; margin-bottom:20px;">
        <span style="background:{color}22; border:1px solid {color}44; padding:6px 14px; border-radius:20px; color:{color}; font-weight:700;">{level}</span>
        <span style="color:#94A3B8;">Testing: <strong class="theme-strong">{lang}</strong></span>
        <span style="margin-left:auto; color:#94A3B8;">Question {min(current_q+1, total_q)} of {total_q}</span>
    </div>
    """, unsafe_allow_html=True)

    # Progress bar
    progress_val = min(1.0, current_q / max(1, total_q))
    st.progress(progress_val)

    # Back button
    if st.button("← Change Level"):
        st.session_state.lang_test_level = None
        st.session_state.lang_test_questions = []
        st.session_state.lang_test_saved = False
        st.rerun()

    # All questions answered → Show results
    if current_q >= total_q:
        st.markdown("---")
        st.markdown("## 🎯 Level Complete! Results & Analysis")
        
        # Calculate scores
        feedbacks = [f for f in st.session_state.lang_test_feedback if f is not None]
        if feedbacks:
            avg_score = sum(f["score"] for f in feedbacks) / len(feedbacks)
        else:
            avg_score = 0

        st.session_state.lang_test_scores[level] = avg_score
        
        # Save to DB ONCE per completed level
        if user_id > 0 and not st.session_state.get("lang_test_saved", False):
            for i, q in enumerate(questions):
                fb = st.session_state.lang_test_feedback[i]
                sc = fb["score"] if fb else 0
                save_language_score(user_id, lang, level, q.get("question", ""), sc)
            st.session_state.lang_test_saved = True
        
        pass_score = LEVEL_CONFIG[level]["pass_score"]
        pct = int((avg_score / 10) * 100)
        passed = pct >= pass_score

        if passed:
            st.success(f"✅ **PASSED {level}!** Score: {pct}% (Required: {pass_score}%)")
        else:
            st.error(f"❌ **Did not pass {level}.** Score: {pct}% (Required: {pass_score}%)")

        # Question-wise breakdown
        st.markdown("### 📊 Question-wise Review")
        for i, q in enumerate(questions):
            fb = st.session_state.lang_test_feedback[i]
            score = fb["score"] if fb else 0
            with st.expander(f"Q{i+1}: {q['question'][:60]}... | Score: {score}/10", expanded=False):
                st.markdown(f"**Your Answer:** {st.session_state.lang_test_answers[i] or '(No answer)'}")
                if fb:
                    if fb.get("strengths"):
                        st.markdown("**✅ Strengths:** " + " | ".join(fb["strengths"]))
                    if fb.get("weaknesses"):
                        st.markdown("**❌ Weaknesses:** " + " | ".join(fb["weaknesses"]))
                    st.markdown(f"**📖 Ideal Answer:** {fb.get('ideal_answer','')}")
                    st.markdown(f"**💡 Tips:** {fb.get('tips','')}")

        # Full readiness report across 3 levels
        all_scores = st.session_state.lang_test_scores
        if len(all_scores) >= 1:
            st.markdown("---")
            report = generate_readiness_report(lang, all_scores)
            overall = report["overall_pct"]
            remaining_levels = [lv for lv in ["Easy", "Medium", "Advanced"] if lv not in all_scores]
            
            verdict_colors = {"success": "#22C55E", "good": "#60A5FA", "warning": "#F59E0B", "danger": "#EF4444"}
            vc = verdict_colors.get(report["verdict_class"], "#94A3B8")
            
            st.markdown(f"""
            <div class="theme-panel" style="border-radius:16px; padding:25px; text-align:center;">
                <div style="font-size:1.1rem; color:#94A3B8; margin-bottom:5px;">{lang} 3-Level Company Readiness ({len(all_scores)}/3 Levels Completed)</div>
                <div style="font-size:3.5rem; font-weight:800; color:{vc};">{overall}%</div>
                <div style="font-size:1.1rem; color:{vc}; margin:10px 0;">{report['verdict'] if not remaining_levels else f"Complete {', '.join(remaining_levels)} to unlock full Company Ready Verdict & Certificate!"}</div>
                <div style="display:flex; justify-content:center; gap:20px; margin-top:15px; flex-wrap:wrap;">
                    {"".join([f'<span class="theme-chip" style="padding:6px 14px; border-radius:10px;">{lv}: <strong>{int((sc/10)*100)}%</strong></span>' for lv, sc in all_scores.items()])}
                </div>
            </div>
            """, unsafe_allow_html=True)

            if report.get("weak_areas") and not remaining_levels:
                st.warning("**Focus Areas:** " + " | ".join(report["weak_areas"]))
            
            # Certificate when earned (all 3 levels or >= 70% weighted)
            if report.get("certificate_earned"):
                st.balloons()
                st.markdown(f"""
                <div class="theme-cert" style="background:linear-gradient(135deg, rgba(37,99,235,0.15), rgba(124,58,237,0.15)); border:2px solid rgba(37,99,235,0.4); border-radius:20px; padding:30px; text-align:center; margin-top:20px;">
                    <div style="font-size:3rem;">🏆</div>
                    <h2 style="margin:10px 0;">Certificate of Completion</h2>
                    <p style="color:#94A3B8;">This certifies that</p>
                    <h3 style="color:#60A5FA;">{st.session_state.user_data.get('name','You') if st.session_state.user_data else 'You'}</h3>
                    <p style="color:#94A3B8;">has successfully demonstrated proficiency in</p>
                    <h3 style="color:#A78BFA;">{lang} Programming</h3>
                    <p style="color:#22C55E; font-weight:700;">Score: {overall}% — Company Interview Ready ✅</p>
                    <p style="color:#64748B; font-size:0.8rem;">SkillSync AI Platform | {__import__('datetime').datetime.now().strftime('%d %B %Y')}</p>
                </div>
                """, unsafe_allow_html=True)
                st.download_button(
                    "📥 Download Certificate (Text)",
                    data=f"Certificate of Completion\n\n{st.session_state.user_data.get('name','') if st.session_state.user_data else ''} has completed {lang} Language Test\nScore: {overall}% | Status: Company Ready\nDate: {__import__('datetime').datetime.now().strftime('%d %B %Y')}\n\nPowered by SkillSync AI",
                    file_name=f"SkillSync_{lang}_Certificate.txt",
                    use_container_width=True
                )
        
        next_level_map = {"Easy": "Medium", "Medium": "Advanced"}
        next_lv = next_level_map.get(level)
        if next_lv:
            col_retry, col_adv, col_next = st.columns(3)
            with col_adv:
                if st.button(f"➡️ Next Level: {next_lv}", use_container_width=True, type="primary"):
                    st.session_state.lang_test_level = next_lv
                    st.session_state.lang_test_questions = []
                    st.session_state.lang_test_current_q = 0
                    st.session_state.lang_test_answers = []
                    st.session_state.lang_test_feedback = []
                    st.session_state.lang_test_saved = False
                    st.rerun()
        else:
            col_retry, col_next = st.columns(2)
        with col_retry:
            if st.button(f"🔄 Retry {level}", use_container_width=True):
                st.session_state.lang_test_questions = []
                st.session_state.lang_test_current_q = 0
                st.session_state.lang_test_answers = []
                st.session_state.lang_test_feedback = []
                st.session_state.lang_test_saved = False
                st.rerun()
        with col_next:
            if st.button("← Choose Another Language", use_container_width=True):
                st.session_state.lang_test_language = None
                st.session_state.lang_test_level = None
                st.session_state.lang_test_questions = []
                st.session_state.lang_test_saved = False
                st.rerun()
        return

    # Show current question
    q = questions[current_q]
    q_text = q.get("question", "")
    q_type = q.get("type", "conceptual")
    q_topic = q.get("topic", "")
    
    type_icons = {"conceptual": "💭", "output": "📤", "code": "⌨️", "debug": "🐛"}
    
    with st.container(border=True):
        st.markdown(f"""
        <div style="margin-bottom:15px;">
            <span style="background:rgba(37,99,235,0.15); border:1px solid rgba(37,99,235,0.3); padding:4px 12px; border-radius:12px; font-size:0.78rem; color:#60A5FA;">{type_icons.get(q_type,'💭')} {q_type.title()}</span>
            <span style="margin-left:8px; background:rgba(255,255,255,0.05); padding:4px 12px; border-radius:12px; font-size:0.78rem; color:#94A3B8;">{q_topic}</span>
        </div>
        <h3 style="line-height:1.6;">{current_q+1}. {q_text}</h3>
        """, unsafe_allow_html=True)

        # Voice + Typing answer
        st.markdown("**Your Answer:** *(Type OR Speak below)*")
        
        ans_col1, ans_col2 = st.columns([3, 1])
        with ans_col1:
            user_answer = st.text_area(
                "Type your answer here",
                value=st.session_state.lang_test_answers[current_q] if current_q < len(st.session_state.lang_test_answers) else "",
                height=120,
                placeholder="Type your answer or use the 🎤 Speak button...",
                key=f"lang_ans_{current_q}",
                label_visibility="collapsed"
            )
            if current_q < len(st.session_state.lang_test_answers):
                st.session_state.lang_test_answers[current_q] = user_answer
        with ans_col2:
            st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
            render_voice_input("type your answer", f"lang_voice_{current_q}")

        # Submit button
        if st.session_state.lang_test_feedback[current_q] is None:
            if st.button("✅ Submit Answer & Get AI Feedback", use_container_width=True, type="primary"):
                ans = st.session_state.lang_test_answers[current_q]
                with st.spinner("🤖 AI is evaluating your answer..."):
                    feedback = evaluate_lang_answer(lang, level, q_text, ans)
                    if user_id > 0 and feedback.get("score", 0) > 0:
                        bench = get_peer_benchmark(user_id, f"{lang}_{level}", feedback["score"] * 10)
                        feedback["better_than"] = bench.get("better_than", 0)
                    st.session_state.lang_test_feedback[current_q] = feedback
                st.rerun()
        
        # Show feedback if submitted
        fb = st.session_state.lang_test_feedback[current_q]
        if fb:
            score = fb.get("score", 0)
            sc_color = "#22C55E" if score >= 7 else "#F59E0B" if score >= 4 else "#EF4444"
            
            st.markdown(f"""
            <div class="theme-panel" style="border-radius:12px; padding:20px; margin-top:15px;">
                <div style="display:flex; align-items:center; gap:15px; margin-bottom:15px;">
                    <div style="font-size:2rem; font-weight:800; color:{sc_color};">{score}/10</div>
                    <div>
                        <div class="theme-strong" style="font-weight:700;">AI Answer Comparison & Evaluation</div>
                        <div style="color:#94A3B8; font-size:0.85rem;">{'Excellent!' if score>=8 else 'Good!' if score>=6 else 'Needs Work'}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            if fb.get("strengths"):
                st.markdown("**✅ Strengths:**")
                for s in fb["strengths"]:
                    st.markdown(f"- {s}")
            if fb.get("weaknesses"):
                st.markdown("**❌ Areas to Improve:**")
                for w in fb["weaknesses"]:
                    st.markdown(f"- {w}")
            
            with st.expander("📖 View Ideal Answer"):
                st.markdown(fb.get("ideal_answer", ""))
            
            st.markdown(f"**💡 Tip:** {fb.get('tips', '')}")
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Peer benchmark (computed once on submit)
            if user_id > 0 and "better_than" in fb:
                better_than = fb["better_than"]
                st.markdown(f"""
                <div style="background:rgba(37,99,235,0.08); border:1px solid rgba(37,99,235,0.2); border-radius:8px; padding:10px 15px; margin-top:10px;">
                    📊 <strong style="color:#60A5FA;">You scored better than {better_than}% of users</strong> testing {lang} at {level} level.
                </div>
                """, unsafe_allow_html=True)
            
            # Next question button
            if st.button(f"Next Question →", use_container_width=True):
                st.session_state.lang_test_current_q += 1
                st.rerun()


# ==========================================
# QUIZ PAGE
# ==========================================

def render_quiz_page():
    render_top_navigation()
    st.markdown('<div class="main-title">📝 Topic Quiz</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Test your knowledge with AI-generated MCQ quizzes. Works for both Government & Technical tracks.</div>', unsafe_allow_html=True)

    user_id = st.session_state.user_data.get("id", 0) if st.session_state.user_data else 0
    is_govt = st.session_state.career_track == "Government Exams"
    topic_dict = GOVT_QUIZ_TOPICS if is_govt else TECH_QUIZ_TOPICS
    track_key = "govt" if is_govt else "tech"
    track_title = "📚 Government Exam Quiz" if is_govt else "🖥️ Technical Knowledge Quiz"
    track_desc = "Practice topic-wise MCQs for UPSC, SSC CGL, Bank PO, NDA, and State PCS." if is_govt else "Test your computer science fundamentals, languages, and technical concepts."

    col1, col2 = st.columns([1, 2.5])

    with col1:
        with st.container(border=True):
            st.subheader("Quiz Settings")
            track_badge_color = "#A78BFA" if is_govt else "#60A5FA"
            st.markdown(f"<div style='font-size:0.85rem; font-weight:700; color:{track_badge_color}; margin-bottom:12px;'>{track_title}</div>", unsafe_allow_html=True)

            exam_label = "Select Government Exam" if is_govt else "Select Technical Subject"
            exam_or_sub = st.selectbox(exam_label, list(topic_dict.keys()), key="quiz_subject")
            topics_list = topic_dict[exam_or_sub]
            topic = st.selectbox("Select Topic", topics_list, key="quiz_topic_select")
            num_q = st.slider("Number of Questions", 5, 15, 10, key="quiz_num_q")
            
            if st.button("🚀 Generate Quiz", use_container_width=True, type="primary"):
                with st.spinner(f"Generating {num_q} questions on {topic}..."):
                    questions = generate_quiz(topic, track_key, num_q)
                    st.session_state.quiz_questions = questions
                    st.session_state.quiz_user_answers = {}
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_saved = False
                    st.session_state.quiz_better_than = None
                    st.session_state.quiz_topic = topic
                st.rerun()

            # Past quiz history
            if user_id > 0:
                st.markdown("---")
                st.markdown("**📊 Your Quiz History**")
                history = get_quiz_history(user_id, track_key)
                if history:
                    for h in history[:5]:
                        color = "#22C55E" if h["best_score"] >= 70 else "#F59E0B" if h["best_score"] >= 50 else "#EF4444"
                        st.markdown(f"""
                        <div style="display:flex; justify-content:space-between; padding:4px 0; border-bottom:1px solid rgba(255,255,255,0.05);">
                            <span class="theme-subtext" style="font-size:0.82rem;">{h['topic'][:20]}</span>
                            <span style="color:{color}; font-weight:700; font-size:0.82rem;">{h['best_score']}%</span>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.caption("No quiz attempts yet.")

    with col2:
        questions = st.session_state.quiz_questions
        if not questions:
            st.info("👈 Configure settings and click **Generate Quiz** to start.")
            return

        topic_display = st.session_state.quiz_topic or "Quiz"
        st.markdown(f"### 📋 {topic_display} Quiz")

        if not st.session_state.quiz_submitted:
            with st.form("quiz_form"):
                for i, q in enumerate(questions):
                    st.markdown(f"**Q{i+1}. {q['question']}**")
                    opts = q.get("options", {})
                    choices = [f"{k}. {v}" for k, v in opts.items()]
                    ans = st.radio(f"q_{i}", choices, key=f"quiz_q_{i}", label_visibility="collapsed", index=None)
                    if ans:
                        st.session_state.quiz_user_answers[i] = ans[0]  # extract "A", "B", etc.
                    st.markdown("---")
                
                submitted = st.form_submit_button("📊 Submit Quiz & See Results", use_container_width=True, type="primary")
                if submitted:
                    st.session_state.quiz_submitted = True
                    st.rerun()
        else:
            # Show results
            result = calculate_quiz_score(questions, st.session_state.quiz_user_answers)
            pct = result["percentage"]
            grade = result["grade"]
            score = result["score"]
            total = result["total"]
            
            # Save to DB ONCE per submission
            better_than = st.session_state.get("quiz_better_than")
            if user_id > 0 and not st.session_state.get("quiz_saved", False):
                save_quiz_score(user_id, track_key, topic_display, score, total, pct)
                bench = get_peer_benchmark(user_id, f"quiz_{topic_display[:20]}", pct)
                better_than = bench.get("better_than", 0)
                st.session_state.quiz_better_than = better_than
                st.session_state.quiz_saved = True
            
            pct_color = "#22C55E" if pct >= 70 else "#F59E0B" if pct >= 50 else "#EF4444"
            
            st.markdown(f"""
            <div class="theme-panel" style="border-radius:16px; padding:25px; text-align:center; margin-bottom:20px;">
                <div style="font-size:3rem; font-weight:800; color:{pct_color};">{pct}%</div>
                <div class="theme-strong" style="font-size:1.2rem; margin:8px 0;">{grade}</div>
                <div style="color:#94A3B8;">{score} correct out of {total} questions</div>
                {f'<div style="margin-top:10px; color:#60A5FA; font-size:0.9rem;">📊 You scored better than <strong>{better_than}%</strong> of users on this topic!</div>' if (user_id > 0 and better_than is not None) else ''}
            </div>
            """, unsafe_allow_html=True)

            # Question review
            st.markdown("### 📖 Review Answers")
            for i, q in enumerate(questions):
                correct_ans = q.get("correct_answer", "")
                user_ans = st.session_state.quiz_user_answers.get(i, "")
                is_correct = user_ans == correct_ans
                icon = "✅" if is_correct else "❌"
                
                with st.expander(f"{icon} Q{i+1}: {q['question'][:70]}..."):
                    opts = q.get("options", {})
                    for k, v in opts.items():
                        if k == correct_ans:
                            st.markdown(f"**✅ {k}. {v}** ← Correct")
                        elif k == user_ans:
                            st.markdown(f"~~❌ {k}. {v}~~ ← Your answer")
                        else:
                            st.markdown(f"{k}. {v}")
                    st.markdown(f"**💡 Explanation:** {q.get('explanation', 'N/A')}")
            
            if st.button("🔄 Retake / New Quiz", use_container_width=True):
                st.session_state.quiz_questions = []
                st.session_state.quiz_submitted = False
                st.session_state.quiz_saved = False
                st.session_state.quiz_better_than = None
                st.session_state.quiz_user_answers = {}
                st.rerun()


# ==========================================
# MAIN APPLICATION ENGINE
# ==========================================

def main():
    if not st.session_state.get('dark_mode', True):
        st.markdown("""
        <style>
        html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #F4F6F9 !important;
            background-image: radial-gradient(at 0% 0%, rgba(37, 99, 235, 0.05) 0px, transparent 50%),
                              radial-gradient(at 100% 0%, rgba(124, 58, 237, 0.04) 0px, transparent 50%) !important;
            color: #0F172A !important;
        }
        h1, h2, h3, h4, h5, h6, .profile-name, .feature-card-title, .metric-val-custom, .theme-strong, .card-heading, .heatmap-title {
            color: #0F172A !important;
        }
        .gauge-svg-text {
            fill: #0F172A !important;
        }
        .glass-container, .feature-card, div[data-testid="stVerticalBlockBorder"], [data-testid="stSidebar"], .theme-panel {
            background: #ffffff !important;
            border: 1px solid #E2E8F0 !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05) !important;
        }
        .metric-card-custom {
            background: #ffffff !important;
            border-top: 1px solid #E2E8F0 !important;
            border-right: 1px solid #E2E8F0 !important;
            border-bottom: 1px solid #E2E8F0 !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.04) !important;
        }
        .hero-quote-box {
            background: #F8FAFC !important;
            border-left: 3.5px solid #7C3AED !important;
        }
        .theme-chip {
            background: #F1F5F9 !important;
            color: #0F172A !important;
            border: 1px solid #E2E8F0 !important;
        }
        .main-title {
            background: none !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
        }
        .subtitle, .feature-card-desc, .metric-label-custom, .metric-subtext-custom, .profile-role, .resume-subtitle-preview, .activity-time, .theme-subtext {
            color: #475569 !important;
        }
        div[data-baseweb="input"], 
        div[data-baseweb="select"] > div,
        div[data-baseweb="textarea"] {
            background-color: #ffffff !important;
            border-color: #CBD5E1 !important;
        }
        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stTextArea"] textarea,
        div[data-baseweb="select"] span {
            color: #0F172A !important;
        }
        p, li, td, label, [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] span, [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li {
            color: #0F172A !important;
        }
        div[data-testid="stExpander"] {
            background: #ffffff !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
        }
        div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary p {
            color: #0F172A !important;
        }
        /* Target generic element class names that Streamlit uses for checkboxes/toggles/radios */
        div[data-testid="stCheckbox"] label, div[data-testid="stCheckbox"] p, div[data-testid="stCheckbox"] span,
        div[data-testid="stToggle"] label, div[data-testid="stToggle"] p, div[data-testid="stToggle"] span,
        div[data-testid="stRadio"] label, div[data-testid="stRadio"] p, div[data-testid="stRadio"] span,
        div[data-testid="stSidebar"] label, div[data-testid="stSidebar"] p, div[data-testid="stSidebar"] span {
            color: #0F172A !important;
        }
        /* Ensure gradient button text remains white, while link/secondary stay crisp */
        .stButton button, .stButton button p, .stButton button span,
        .stDownloadButton button, .stDownloadButton button p, .stDownloadButton button span {
            color: #ffffff !important;
        }
        /* Dropdown selection lists contrast fix */
        div[role="listbox"] div, div[role="option"] {
            color: #0F172A !important;
            background-color: #ffffff !important;
        }
        div[role="option"]:hover {
            background-color: #F1F5F9 !important;
        }
        .search-container { background: #F1F5F9 !important; border: 1px solid #E2E8F0 !important; }
        .search-container input { color: #0F172A !important; }
        .notif-bell { color: #334155 !important; }
        .resume-title-preview { color: #0F172A !important; }
        .activity-title { color: #0F172A !important; }
        .stButton > button { color: #ffffff !important; }
        </style>
        """, unsafe_allow_html=True)
        
    if not st.session_state.logged_in and not st.session_state.guest_mode:
        # Check for auto-login cache
        import os, json
        if os.path.exists("auth.json"):
            try:
                with open("auth.json", "r") as f:
                    cached_user = json.load(f)
                if cached_user:
                    st.session_state.user_data = cached_user
                    st.session_state.logged_in = True
                    saved_track = cached_user.get("user_track", "")
                    if saved_track in ["Corporate & Tech", "Government Exams"]:
                        st.session_state.career_track = saved_track
                        st.session_state.user_track_selected = True
                        if saved_track == "Government Exams":
                            st.session_state.job_role = "UPSC Civil Services"
                    else:
                        st.session_state.user_track_selected = False
                    st.session_state.page = "Dashboard"
                    st.session_state.chat_history = [
                        {"role": "ai", "content": f"Hello {cached_user['name']}! I am your SkillSync AI Career Coach. Let's audit your skill gap and build your career roadmap!"}
                    ]
                    st.rerun()
            except:
                pass
                
    if not st.session_state.logged_in and not st.session_state.guest_mode:
        if st.session_state.page == "register":
            render_register()
        else:
            render_login()
    else:
        # Track selection for newly logged-in users — show BEFORE anything else
        if st.session_state.logged_in and not st.session_state.user_track_selected:
            render_track_selection()
            return
        
        render_sidebar()
        
        page = st.session_state.page
        if page == "Dashboard":
            render_dashboard_page()
        elif page == "Resume Analyzer":
            render_resume_analyzer_page()
        elif page == "Resume Builder":
            render_resume_builder_page()
        elif page == "ATS Score":
            render_ats_score_page()
        elif page == "Skill Gap":
            render_skill_gap_page()
        elif page == "AI Career Coach":
            render_career_coach_page()
        elif page == "Mock Interview":
            render_mock_interview_page()
        elif page == "Language Test":
            render_language_test_page()
        elif page == "Quiz":
            render_quiz_page()
        elif page == "Career Roadmap":
            render_roadmap_page()
        elif page == "Cover Letter":
            render_cover_letter_page()
        elif page == "Courses":
            render_courses_page()
        elif page == "Job Match":
            render_job_match_page()
        elif page == "Progress Tracker":
            render_progress_tracker_page()
        elif page == "Achievements":
            render_achievements_page()
        elif page == "Profile":
            render_profile_page()
        elif page == "Settings":
            render_settings_page()
        elif page == "TrackSelection":
            render_track_selection()
        else:
            render_dashboard_page()

if __name__ == "__main__":
    main()