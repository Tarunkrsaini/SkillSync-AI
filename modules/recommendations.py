"""
Course, Certification, and Project Recommendations based on job role and skill gaps.
"""

TECH_RECOMMENDATIONS = {
    "Data Scientist": {
        "courses": [
            {"name": "Machine Learning by Andrew Ng", "platform": "Coursera", "link": "https://www.coursera.org/learn/machine-learning", "free": False},
            {"name": "Python for Data Science", "platform": "IBM / Coursera", "link": "https://www.coursera.org/professional-certificates/ibm-data-science", "free": False},
            {"name": "Kaggle Learn (Free)", "platform": "Kaggle", "link": "https://www.kaggle.com/learn", "free": True},
            {"name": "Statistics for Data Science", "platform": "YouTube / StatQuest", "link": "https://www.youtube.com/@statquest", "free": True},
        ],
        "certifications": [
            {"name": "Google Data Analytics Certificate", "platform": "Coursera", "link": "https://www.coursera.org/professional-certificates/google-data-analytics"},
            {"name": "IBM Data Science Professional", "platform": "Coursera", "link": "https://www.coursera.org/professional-certificates/ibm-data-science"},
            {"name": "AWS Certified Machine Learning Specialty", "platform": "AWS", "link": "https://aws.amazon.com/certification/certified-machine-learning-specialty/"},
        ],
        "projects": [
            {"name": "House Price Prediction", "desc": "Regression model using scikit-learn", "difficulty": "Easy"},
            {"name": "Customer Churn Analysis", "desc": "Classification + EDA with Pandas/Seaborn", "difficulty": "Medium"},
            {"name": "NLP Sentiment Analyzer", "desc": "Tweet sentiment using BERT/transformers", "difficulty": "Advanced"},
        ]
    },
    "AI/ML Engineer": {
        "courses": [
            {"name": "Deep Learning Specialization", "platform": "Coursera (deeplearning.ai)", "link": "https://www.coursera.org/specializations/deep-learning", "free": False},
            {"name": "Fast.ai Practical Deep Learning", "platform": "fast.ai", "link": "https://www.fast.ai/", "free": True},
            {"name": "Hugging Face NLP Course", "platform": "Hugging Face", "link": "https://huggingface.co/learn/nlp-course", "free": True},
        ],
        "certifications": [
            {"name": "TensorFlow Developer Certificate", "platform": "Google", "link": "https://www.tensorflow.org/certificate"},
            {"name": "AWS ML Specialty", "platform": "AWS", "link": "https://aws.amazon.com/certification/certified-machine-learning-specialty/"},
            {"name": "Microsoft Azure AI Engineer", "platform": "Microsoft", "link": "https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-engineer/"},
        ],
        "projects": [
            {"name": "Image Classifier (CNN)", "desc": "Classify images using PyTorch/TensorFlow", "difficulty": "Easy"},
            {"name": "Chatbot with Transformers", "desc": "Build a QA chatbot using Hugging Face", "difficulty": "Medium"},
            {"name": "RAG Pipeline", "desc": "Retrieval Augmented Generation system", "difficulty": "Advanced"},
        ]
    },
    "Web Developer": {
        "courses": [
            {"name": "The Web Developer Bootcamp", "platform": "Udemy (Colt Steele)", "link": "https://www.udemy.com/course/the-web-developer-bootcamp/", "free": False},
            {"name": "freeCodeCamp Full Stack", "platform": "freeCodeCamp", "link": "https://www.freecodecamp.org/", "free": True},
            {"name": "JavaScript 30 (Free)", "platform": "Wes Bos", "link": "https://javascript30.com/", "free": True},
        ],
        "certifications": [
            {"name": "Meta Front-End Developer", "platform": "Coursera", "link": "https://www.coursera.org/professional-certificates/meta-front-end-developer"},
            {"name": "AWS Cloud Practitioner", "platform": "AWS", "link": "https://aws.amazon.com/certification/certified-cloud-practitioner/"},
        ],
        "projects": [
            {"name": "Portfolio Website", "desc": "Personal portfolio with HTML/CSS/JS", "difficulty": "Easy"},
            {"name": "E-commerce Site", "desc": "Full stack app with React + Node.js + MongoDB", "difficulty": "Medium"},
            {"name": "Real-time Chat App", "desc": "WebSocket-based app with Socket.io", "difficulty": "Advanced"},
        ]
    },
    "Software Engineer": {
        "courses": [
            {"name": "CS50 (Harvard)", "platform": "edX", "link": "https://cs50.harvard.edu/", "free": True},
            {"name": "Data Structures & Algorithms", "platform": "Coursera (UC San Diego)", "link": "https://www.coursera.org/specializations/data-structures-algorithms", "free": False},
            {"name": "NeetCode DSA (Free)", "platform": "YouTube / NeetCode", "link": "https://neetcode.io/", "free": True},
        ],
        "certifications": [
            {"name": "Oracle Java Programmer Certification", "platform": "Oracle", "link": "https://education.oracle.com/java-se-programmer-i/pexam_1Z0-808"},
            {"name": "GitHub Actions Certification", "platform": "GitHub", "link": "https://resources.github.com/learn/certifications/"},
        ],
        "projects": [
            {"name": "Task Manager CLI", "desc": "Command-line task manager in Python/Java", "difficulty": "Easy"},
            {"name": "REST API Backend", "desc": "CRUD API with FastAPI / Spring Boot", "difficulty": "Medium"},
            {"name": "Distributed System Simulation", "desc": "Simulate consensus algorithms", "difficulty": "Advanced"},
        ]
    },
    "Cloud Engineer": {
        "courses": [
            {"name": "AWS Solutions Architect", "platform": "acloudguru / Udemy", "link": "https://www.udemy.com/course/aws-certified-solutions-architect-associate-saa-c03/", "free": False},
            {"name": "Google Cloud Fundamentals (Free)", "platform": "Google Cloud Skills Boost", "link": "https://cloudskillsboost.google/", "free": True},
        ],
        "certifications": [
            {"name": "AWS Solutions Architect Associate", "platform": "AWS", "link": "https://aws.amazon.com/certification/certified-solutions-architect-associate/"},
            {"name": "Google Cloud Associate Engineer", "platform": "Google", "link": "https://cloud.google.com/certification/cloud-engineer"},
            {"name": "Azure Administrator AZ-104", "platform": "Microsoft", "link": "https://learn.microsoft.com/en-us/credentials/certifications/azure-administrator/"},
        ],
        "projects": [
            {"name": "Deploy App on AWS EC2", "desc": "Deploy a web app with Nginx on EC2", "difficulty": "Easy"},
            {"name": "Serverless API with Lambda", "desc": "Build a serverless REST API on AWS", "difficulty": "Medium"},
            {"name": "Kubernetes Cluster Setup", "desc": "Deploy microservices on EKS/GKE", "difficulty": "Advanced"},
        ]
    },
    "Frontend Developer": {
        "courses": [
            {"name": "React - The Complete Guide", "platform": "Udemy (Academind)", "link": "https://www.udemy.com/course/react-the-complete-guide-incl-redux/", "free": False},
            {"name": "CSS Tricks & Flexbox/Grid (Free)", "platform": "CSS-Tricks", "link": "https://css-tricks.com/", "free": True},
        ],
        "certifications": [
            {"name": "Meta Front-End Developer Professional", "platform": "Coursera", "link": "https://www.coursera.org/professional-certificates/meta-front-end-developer"},
        ],
        "projects": [
            {"name": "Weather App", "desc": "React app consuming OpenWeatherMap API", "difficulty": "Easy"},
            {"name": "Admin Dashboard", "desc": "Full dashboard with charts (Recharts/Chart.js)", "difficulty": "Medium"},
            {"name": "Design System Library", "desc": "Component library with Storybook", "difficulty": "Advanced"},
        ]
    },
    "Backend Developer": {
        "courses": [
            {"name": "Node.js, Express & MongoDB Bootcamp", "platform": "Udemy", "link": "https://www.udemy.com/course/nodejs-express-mongodb-bootcamp/", "free": False},
            {"name": "FastAPI Tutorial (Free)", "platform": "FastAPI Docs", "link": "https://fastapi.tiangolo.com/tutorial/", "free": True},
        ],
        "certifications": [
            {"name": "Meta Backend Developer Professional", "platform": "Coursera", "link": "https://www.coursera.org/professional-certificates/meta-back-end-developer"},
            {"name": "MongoDB Associate Developer", "platform": "MongoDB University", "link": "https://www.mongodb.com/certification"},
        ],
        "projects": [
            {"name": "Blog REST API", "desc": "CRUD API with authentication (JWT)", "difficulty": "Easy"},
            {"name": "E-commerce Backend", "desc": "Products, cart, orders + payment integration", "difficulty": "Medium"},
            {"name": "Real-time Notification System", "desc": "Event-driven architecture with queues", "difficulty": "Advanced"},
        ]
    },
    "Full Stack Developer": {
        "courses": [
            {"name": "The MERN Stack Bootcamp", "platform": "Udemy", "link": "https://www.udemy.com/course/mern-stack-front-to-back/", "free": False},
            {"name": "Full Stack Open (Free)", "platform": "University of Helsinki", "link": "https://fullstackopen.com/", "free": True},
        ],
        "certifications": [
            {"name": "Meta Full Stack Developer", "platform": "Coursera", "link": "https://www.coursera.org/professional-certificates/meta-full-stack-engineer"},
        ],
        "projects": [
            {"name": "Blog with CRUD", "desc": "MERN/MEAN stack blog application", "difficulty": "Easy"},
            {"name": "Social Media App", "desc": "Full stack social app with auth + feed", "difficulty": "Medium"},
            {"name": "Real-time Collaborative App", "desc": "Multi-user document editor (like Notion)", "difficulty": "Advanced"},
        ]
    },
}

GOVT_RECOMMENDATIONS = {
    "UPSC Civil Services": {
        "courses": [
            {"name": "NCERT Foundation Course", "platform": "YouTube / NCERT", "link": "https://ncert.nic.in/", "free": True},
            {"name": "Vision IAS Mains Courses", "platform": "Vision IAS", "link": "https://www.visionias.in/", "free": False},
            {"name": "Unacademy UPSC Prelims", "platform": "Unacademy", "link": "https://unacademy.com/goal/upsc-cse", "free": False},
        ],
        "certifications": [
            {"name": "IGNOU BA Public Administration", "platform": "IGNOU", "link": "https://www.ignou.ac.in/"},
        ],
        "books": [
            {"name": "Indian Polity - M. Laxmikanth", "topic": "Polity"},
            {"name": "Modern India - Bipin Chandra", "topic": "History"},
            {"name": "Indian Economy - Ramesh Singh", "topic": "Economy"},
            {"name": "Certificate Physical Geography - GC Leong", "topic": "Geography"},
        ]
    },
    "SSC CGL": {
        "courses": [
            {"name": "SSC CGL Complete Course", "platform": "Adda247", "link": "https://www.adda247.com/", "free": False},
            {"name": "Quant & Reasoning (Free)", "platform": "YouTube / Rakesh Yadav", "link": "https://www.youtube.com/@RakeshYadavReadersPublication", "free": True},
        ],
        "certifications": [],
        "books": [
            {"name": "Quantitative Aptitude - R.S. Aggarwal", "topic": "Quantitative Aptitude"},
            {"name": "A Modern Approach to Verbal Reasoning - R.S. Aggarwal", "topic": "Reasoning"},
            {"name": "Lucent's General Knowledge", "topic": "General Awareness"},
        ]
    },
    "Bank PO / Clerk": {
        "courses": [
            {"name": "IBPS PO Complete Preparation", "platform": "Oliveboard", "link": "https://www.oliveboard.in/", "free": False},
            {"name": "Banking Awareness (Free)", "platform": "YouTube / Adda247", "link": "https://www.youtube.com/@Adda247", "free": True},
        ],
        "certifications": [
            {"name": "NISM Financial Markets Certification", "platform": "NISM", "link": "https://www.nism.ac.in/"}
        ],
        "books": [
            {"name": "Quantitative Aptitude - R.S. Aggarwal", "topic": "Quantitative Aptitude"},
            {"name": "Arihant's Banking Awareness", "topic": "Banking Awareness"},
        ]
    },
    "NDA / CDS (Defense)": {
        "courses": [
            {"name": "NDA Mathematics Complete", "platform": "YouTube / Centurion Defence Academy", "link": "https://www.youtube.com/@CenturionDefenceAcademy", "free": True},
        ],
        "certifications": [],
        "books": [
            {"name": "NDA Mathematics - R.D. Sharma", "topic": "Mathematics"},
            {"name": "Pathfinder for NDA/NA - Arihant", "topic": "All Subjects"},
        ]
    },
    "State PCS": {
        "courses": [
            {"name": "State PCS Complete Course", "platform": "Drishti IAS", "link": "https://www.drishtiias.com/", "free": False},
        ],
        "certifications": [],
        "books": [
            {"name": "State Specific GK Book", "topic": "State History & Geography"},
            {"name": "CSAT Paper 2 Guide - Arihant", "topic": "Aptitude (CSAT)"},
        ]
    },
}


def get_recommendations(job_role: str, track: str = "tech") -> dict:
    """Get courses, certs, projects for a job role."""
    if track == "govt":
        return GOVT_RECOMMENDATIONS.get(job_role, {
            "courses": [], "certifications": [], "books": []
        })
    else:
        return TECH_RECOMMENDATIONS.get(job_role, {
            "courses": [], "certifications": [], "projects": []
        })


def get_all_roles(track: str = "tech") -> list:
    if track == "govt":
        return list(GOVT_RECOMMENDATIONS.keys())
    return list(TECH_RECOMMENDATIONS.keys())
