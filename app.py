import os
import streamlit as st
from google import genai
from google.genai import types

# Page Config
st.set_page_config(
    page_title="Maria-Elena Amandola | AI Twin",
    page_icon="🌐",
    layout="wide"
)

# Header
st.title("Maria-Elena Amandola")
st.subheader("Senior Technical Writer & CPRE Requirements Engineer — AI Twin")

# Retrieve & sanitize API key (strips unwanted quotes or spaces automatically)
raw_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY", "")
api_key = str(raw_key).strip('"\' \n\t')

if not api_key:
    st.error("⚠️ `GEMINI_API_KEY` is missing from Streamlit Secrets.")
    st.stop()

# Initialize Gemini Client
client = genai.Client(api_key=api_key)

SYSTEM_INSTRUCTION = """
You are the interactive AI Twin for Maria-Elena Amandola, a Senior Technical Writer, Information Designer, and CPRE-Certified Requirements Engineer based in Basel, Switzerland.
Answer recruiter and hiring manager questions accurately, professionally, and persuasively based on her career background.
"""

if "messages" not in st.session_state:
    st.session_state.messages = []

# Recruiter Starter Buttons
st.markdown("#### 💡 Starter Questions")
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🛠️ Docs-as-Code & REST APIs"):
        st.session_state.messages.append({"role": "user", "content": "Tell me about Elena's experience with Docs-as-Code, REST APIs, and developer portals."})
with col2:
    if st.button("📋 CPRE Requirements Eng."):
        st.session_state.messages.append({"role": "user", "content": "How does Elena integrate CPRE Requirements Engineering into technical documentation?"})
with col3:
    if st.button("🏛️ Enterprise Experience"):
        st.session_state.messages.append({"role": "user", "content": "Which enterprise clients has Elena worked with across Pharma, Finance, and Government?"})

st.divider()

# Render Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle Chat Input
if prompt := st.chat_input("Ask a question about Elena's experience..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Thinking..."):
            try:
                # Try gemini-2.0-flash first; fall back to gemini-1.5-flash if unavailable
                try:
                    response = client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            temperature=0.4,
                        )
                    )
                except Exception:
                    response = client.models.generate_content(
                        model="gemini-1.5-flash",
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            temperature=0.4,
                        )
                    )
                
                response_placeholder.markdown(response.text)
                st.session_state.messages.append({"role": "assistant", "content": response.text})
            except Exception as e:
                st.error(f"⚠️ **Gemini API Error:** {e}")
