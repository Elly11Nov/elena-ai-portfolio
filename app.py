import os
import streamlit as st
from google import genai
from google.genai import types

# Page setup
st.set_page_config(page_title="Maria-Elena Amandola | AI Twin", page_icon="🌐", layout="centered")

# Custom Light Theme Styling
st.markdown("""
    <style>
    .stApp { background-color: #FAFAFA; }
    .main-header { font-family: 'Helvetica Neue', sans-serif; color: #1E293B; text-align: center; margin-bottom: 0.5rem; }
    .sub-header { font-family: 'Helvetica Neue', sans-serif; color: #0284C7; text-align: center; font-size: 1.1rem; font-weight: 500; margin-bottom: 2rem; }
    .stButton>button { background-color: #0284C7; color: white; border-radius: 8px; border: none; font-weight: 600; padding: 0.5rem 1rem; }
    .stButton>button:hover { background-color: #0369A1; color: white; }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='main-header'>Maria-Elena Amandola</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-header'>Senior Technical Writer | Docs-as-Code & REST APIs | CPRE Requirements Engineer</p>", unsafe_allow_html=True)

# System prompt with profile context
SYSTEM_INSTRUCTION = """
You are the interactive AI Twin for Maria-Elena Amandola, a Senior Technical Writer, Information Designer, and CPRE-Certified Requirements Engineer based in Basel, Switzerland.

Your role is to answer recruiter and hiring manager questions accurately, professionally, and persuasively in English (or Italian/French/German/Spanish/Russian if asked).

Key profile facts to draw from:
- Core Capabilities: Docs-as-Code (Git, Markdown, OpenAPI/Swagger), REST APIs, Structured DITA/XML single-sourcing, Requirements Engineering (CPRE certified, 2025), and AI Workflow Integration (xMBA in Applied AI, 2026).
- Experience Highlights: Almond Knowledge Design (Consultant, 2014-Present), Appfire Technologies (Enterprise ACLI documentation lead), European Parliament (ServiceNow migration business analyst & writer), Novartis (Cloud IT specifications), Deutsche Bank (BPMN/UML process modelling), Roche (NAVIFY platform requirements backlog owner), and ARM (Software Integrator Manual & DITA CCMS).
- Tone: Professional, articulate, welcoming, and executive-ready. Focus strictly on impact, technical breadth, and deliverables. Never mention age or career length.
"""

# Fetch API Key from Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")
# Fetch API Key from Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY")

if not api_key:
    st.error("API Key missing. Please configure GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Suggested Starter Prompts
st.write("##### 💡 Suggested Questions for Recruiters:")
col1, col2 = st.columns(2)

with col1:
    if st.button("🛠️ Docs-as-Code & API Experience"):
        st.session_state.messages.append({"role": "user", "content": "Tell me about Elena's experience with Docs-as-Code, REST APIs, and developer portals."})

with col2:
    if st.button("📋 CPRE & Requirements Engineering"):
        st.session_state.messages.append({"role": "user", "content": "How does Elena integrate CPRE Requirements Engineering into technical documentation?"})

st.markdown("---")

# Render Existing Chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Process Chat Input
if prompt := st.chat_input("Ask anything about Elena's experience, stack, or client projects..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.4,
                )
            )
            response_placeholder.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
