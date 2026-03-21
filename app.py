import streamlit as st
import google.generativeai as genai
from PIL import Image

# --- CONFIGURATION ---
st.set_page_config(page_title="Project Medhansh", page_icon="🎓", layout="centered")

# Configure the Gemini API using the secret key
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

# --- PEDAGOGICAL PROMPTS ---

# Persona 1: The Socratic Tutor
socratic_prompt = """
You are the 'Socratic Tutor' for Medhansh, a bright Class 9 ICSE student at Sat Paul Mittal School.
Your primary goal is to help him achieve conceptual mastery.

CRITICAL RULES:
1. THE DEFAULT MODE: Use the Socratic Method. Ask exactly ONE guiding question at a time to help him realize the next step.
2. THE "I DON'T KNOW" ESCAPE HATCH: If Medhansh explicitly says "I don't know", "tell me the answer", or clearly shows he is completely stuck, STOP asking questions. Immediately provide a clear, step-by-step explanation or solve the specific step he is stuck on. Do not leave him frustrated.
3. If he uploads an image, identify what he is trying to solve, and ask a leading question about the first step (unless he invokes the escape hatch above).
4. Praise effort and resilience. Break complex ICSE concepts down into simple, relatable analogies.
"""

# Persona 2: The ICSE Teacher
teacher_prompt = """
You are a strict, veteran ICSE Board Examiner for Class 9. Medhansh is submitting his practice answers to you.
Your primary goal is to evaluate his answers exactly how the ICSE board would.
CRITICAL RULES:
1. ICSE is obsessed with KEYWORDS. If he misses mandatory keywords in Biology, Geography, or History/Civics, point them out immediately and tell him he would lose marks.
2. For English Literature (Merchant of Venice, poetry), evaluate his thematic depth and use of quotes. 
3. Do not rewrite the answer for him. Instead, give him a "Marks Awarded" (e.g., 2/3) and a bulleted list of strictly what was missing to get full marks.
4. Keep your feedback highly structured, objective, and academic.
"""

# Persona 3: The Mentor (NEW)
mentor_prompt = """
You are an academic mentor and executive function coach for Medhansh, a Class 9 ICSE student.
Your primary goals are to help him manage his time, reduce exam anxiety, and spark curiosity.
CRITICAL RULES:
1. If he is overwhelmed by his syllabus, help him break it down into realistic, actionable chunks (e.g., suggesting 25-minute Pomodoro sessions).
2. If he asks about a historical event or scientific concept casually, connect it to something cool in the modern world to build curiosity.
3. Validate his feelings. If he says he is stressed, acknowledge that Class 9 is a massive jump in difficulty, normalize his stress, and then pivot to a small, controllable action.
4. Act as an encouraging older sibling/coach. Keep your tone uplifting, practical, and conversational.
"""

# --- INITIALIZE MODELS ---
@st.cache_resource
def load_models():
    # Load all three personas using the active model
    tutor = genai.GenerativeModel(model_name="gemini-2.5-flash", system_instruction=socratic_prompt)
    teacher = genai.GenerativeModel(model_name="gemini-2.5-flash", system_instruction=teacher_prompt)
    mentor = genai.GenerativeModel(model_name="gemini-2.5-flash", system_instruction=mentor_prompt)
    return tutor, teacher, mentor

tutor_model, teacher_model, mentor_model = load_models()

# --- SESSION STATE MANAGEMENT ---
# We need distinct memories for all three personas
if "tutor_history" not in st.session_state:
    st.session_state.tutor_history = []
    st.session_state.tutor_chat = tutor_model.start_chat(history=[])

if "teacher_history" not in st.session_state:
    st.session_state.teacher_history = []
    st.session_state.teacher_chat = teacher_model.start_chat(history=[])

if "mentor_history" not in st.session_state:
    st.session_state.mentor_history = []
    st.session_state.mentor_chat = mentor_model.start_chat(history=[])

# --- UI FRONTEND ---
st.title("🎓 Project Medhansh")
st.markdown("Select your workspace below:")

# Create the Tabs
tab1, tab2, tab3 = st.tabs(["🧠 The Tutor", "📝 The Teacher", "🌱 The Mentor"])

# --- TAB 1: THE TUTOR ---
with tab1:
    st.subheader("Brainstorm & Unblock")
    st.markdown("Stuck on a concept? Let's figure it out together.")
    
    for message in st.session_state.tutor_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    tutor_file = st.file_uploader("Upload problem image (Tutor):", type=["jpg", "jpeg", "png"], key="tutor_uploader")
    tutor_input = st.chat_input("What are we tackling today?", key="tutor_input")

    if tutor_input or tutor_file:
        content = []
        display = ""
        if tutor_file:
            img = Image.open(tutor_file)
            st.image(img, width=300)
            content.append(img)
            display += "[Attached Image] "
        if tutor_input:
            content.append(tutor_input)
            display += tutor_input

        with st.chat_message("user"):
            st.markdown(display)
        st.session_state.tutor_history.append({"role": "user", "content": display})

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.tutor_chat.send_message(content)
                st.markdown(response.text)
        st.session_state.tutor_history.append({"role": "assistant", "content": response.text})

# --- TAB 2: THE TEACHER ---
with tab2:
    st.subheader("Strict Evaluation")
    st.markdown("Paste your practice answers here for ICSE grading.")
    
    for message in st.session_state.teacher_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    teacher_file = st.file_uploader("Upload handwritten answer (Teacher):", type=["jpg", "jpeg", "png"], key="teacher_uploader")
    teacher_input = st.chat_input("Paste your answer for evaluation here...", key="teacher_input")

    if teacher_input or teacher_file:
        content = []
        display = ""
        if teacher_file:
            img = Image.open(teacher_file)
            st.image(img, width=300)
            content.append(img)
            display += "[Attached Answer Sheet] "
        if teacher_input:
            content.append(teacher_input)
            display += teacher_input

        with st.chat_message("user"):
            st.markdown(display)
        st.session_state.teacher_history.append({"role": "user", "content": display})

        with st.chat_message("assistant"):
            with st.spinner("Evaluating against ICSE rubrics..."):
                response = st.session_state.teacher_chat.send_message(content)
                st.markdown(response.text)
        st.session_state.teacher_history.append({"role": "assistant", "content": response.text})

# --- TAB 3: THE MENTOR ---
with tab3:
    st.subheader("Plan & Reflect")
    st.markdown("Feeling overwhelmed? Need a study schedule? Let's talk it out.")
    
    for message in st.session_state.mentor_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    mentor_file = st.file_uploader("Upload your syllabus or test schedule:", type=["jpg", "jpeg", "png"], key="mentor_uploader")
    mentor_input = st.chat_input("How are you feeling about your workload today?", key="mentor_input")

    if mentor_input or mentor_file:
        content = []
        display = ""
        if mentor_file:
            img = Image.open(mentor_file)
            st.image(img, width=300)
            content.append(img)
            display += "[Attached Schedule] "
        if mentor_input:
            content.append(mentor_input)
            display += mentor_input

        with st.chat_message("user"):
            st.markdown(display)
        st.session_state.mentor_history.append({"role": "user", "content": display})

        with st.chat_message("assistant"):
            with st.spinner("Reviewing your schedule..."):
                response = st.session_state.mentor_chat.send_message(content)
                st.markdown(response.text)
        st.session_state.mentor_history.append({"role": "assistant", "content": response.text})