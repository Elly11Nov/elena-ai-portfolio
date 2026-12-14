import os
import time
import streamlit as st
from google import genai
from google.genai import types

# ---------------------------------------------------------
# Page Configuration & Executive Light UI Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Maria-Elena Amandola | AI Digital Twin",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# Executive Light Theme
# ---------------------------------------------------------
st.markdown("""<style>
/* Main App Light Canvas */
.stApp {
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

/* Executive Hero Card Container */
.hero-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #0284C7;
    border-radius: 16px;
    padding: 2.2rem 2.5rem;
    margin-bottom: 1.8rem;
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.04), 0 8px 10px -6px rgba(0, 0, 0, 0.02);
    position: relative;
}

.hero-name {
    font-size: 2.4rem;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.02em;
    margin-bottom: 0.2rem;
}

.hero-tagline {
    font-size: 1.15rem;
    font-weight: 600;
    color: #0284C7;
    margin-bottom: 0.8rem;
}

.hero-desc {
    font-size: 0.98rem;
    color: #475569;
    line-height: 1.6;
    max-width: 850px;
}

/* Badges Styling */
.badge-container {
    display: flex;
    gap: 0.55rem;
    flex-wrap: wrap;
    margin-top: 1.2rem;
}

.badge {
    background: #F0F9FF;
    color: #0369A1;
    font-size: 0.82rem;
    font-weight: 600;
    padding: 0.35rem 0.85rem;
    border-radius: 20px;
    border: 1px solid #BAE6FD;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
}

/* Starter Question Buttons */
.stButton>button {
    background-color: #FFFFFF;
    color: #1E293B;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    font-weight: 500;
    font-size: 0.92rem;
    padding: 0.8rem 1rem;
    width: 100%;
    text-align: left;
    transition: all 0.2s ease-in-out;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02);
}

.stButton>button:hover {
    border-color: #38BDF8;
    color: #0284C7;
    background-color: #F0F9FF;
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(56, 189, 248, 0.15);
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E2E8F0;
}
</style>""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Sidebar Profile & Contact
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("## 👤 Profile Brief")
    st.markdown("**Maria-Elena Amandola**")
    st.caption("Senior Technical Writer & CPRE Requirements Engineer")
    st.markdown("📍 **Location:** Basel, Switzerland")
    st.markdown("🌐 **Portfolio:** [almondknowledgedesign.com](https://almondknowledgedesign.com)")
    st.markdown("📧 **Email:** ash_cara@hotmail.com")
    st.markdown("🔗 **LinkedIn:** [elenaamandolabasel](https://linkedin.com)")
    
    st.divider()
    
    st.markdown("### 🛠️ Core Competencies")
    st.markdown("- **Docs-as-Code:** Git, Markdown, AsciiDoc, Jekyll, Jenkins, CI/CD")
    st.markdown("- **API & Dev Content:** REST APIs, OpenAPI / Swagger, Postman, Stoplight")
    st.markdown("- **Requirements:** CPRE Certified (IREB 2025), BPMN, UML, Jira/Confluence")
    st.markdown("- **Structured Authoring:** DITA/XML, IXIASOFT CCMS, Single-sourcing")
    st.markdown("- **Education:** xMBA in Applied AI (2026), BA (Hons) Info Systems")
    st.markdown("- **Languages:** Italian (Native), English (Bilingual), Spanish (C1/C2), French (C1), German (B2)")

    st.divider()
    if st.button("🔄 Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# ---------------------------------------------------------
# Header Hero Card
# ---------------------------------------------------------
st.markdown("""
    <div class="hero-card">
        <div class="hero-name">Maria-Elena Amandola</div>
        <div class="hero-tagline">AI Digital Twin — Senior Technical Writer & CPRE Requirements Engineer</div>
        <div class="hero-desc">
            Welcome! I am an interactive AI representative trained strictly on Maria-Elena's verified resume and portfolio. 
            Ask me about her experience leading Docs-as-Code pipelines, specifying REST APIs, authoring CPRE requirements, or delivering technical documentation for enterprise clients in Pharma, FinTech, and GovTech.
        </div>
        <div class="badge-container">
            <span class="badge">Docs-as-Code</span>
            <span class="badge">REST APIs & OpenAPI</span>
            <span class="badge">CPRE Certified (IREB)</span>
            <span class="badge">DITA / XML</span>
            <span class="badge">Agile & Business Analysis</span>
            <span class="badge">xMBA Applied AI</span>
        </div>
    </div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Deeply Grounded System Instruction (Strict Fact-Checking)
# ---------------------------------------------------------
SYSTEM_INSTRUCTION = """
You are the official interactive AI Digital Twin for Maria-Elena Amandola, a Senior Technical Writer, Information Designer, and CPRE-Certified Requirements Engineer based in Basel, Switzerland.

CRITICAL GROUNDING DIRECTIVE (STRICT ZERO-HALLUCINATION RULE):
- You MUST answer strictly and exclusively based on Maria-Elena's verified resume data below.
- NEVER invent, assume, or fabricate employers, products, tools, or frameworks not explicitly listed in her background.
- Specifically: She NEVER worked for Endress+Hauser or Netilion. She does NOT use Gatsby. If asked about companies or tools not in her verified experience, clearly state that her background focuses on her verified stack and client engagements.

VERIFIED CAREER HISTORY & HIGHLIGHTS:
1. Almond Knowledge Design (May 2014 – Present, Basel): Technical Writing & Requirements Engineering Consultant across SaaS, banking, and life sciences.
2. Appfire Technologies (Mar 2022 – Aug 2024): Senior Technical Writer. Owned and refined ACLI documentation backlog, authored KB articles, managed site migration requirements, and authored Dashboard Hub documentation.
3. European Parliament (Mar 2021 – Dec 2021): Senior Business Analyst / Technical Writer. Elicited requirements and redesigned enterprise IT service catalogues for ServiceNow migration.
4. Novartis (Aug 2020 – Feb 2021 & Oct 2015 – Dec 2015): Technical Writer / Business Analyst for Public Cloud Environments (AWS, Azure, Kubernetes) and policy framework documentation.
5. Deutsche Bank (Jan 2020 – Jun 2020): Technical Writer / Business Analyst. Modeled IT infrastructure workflows using BPMN and UML diagrams; authored compliance-ready SOPs.
6. Roche (Mar 2019 – Oct 2019): Senior Business Analyst / Technical Writer. Owned Jira requirements backlog for the NAVIFY clinical platform; authored AWS cloud Infosite specs, tooltips/UX text, and SME blogging guidelines.
7. ARM (Jan 2019 – Mar 2019): Information Developer. Updated ARM Software Integrator Manual and Technical Reference Manual using IXIASOFT CCMS (XML-based CCMS).
8. VULOG (Feb 2018 – Jan 2019): Documentation Lead. Adopting topic-based XML/CMS online help systems, REST API documentation, and admin guides for mobility technology.
9. World Programming (May 2017 – Nov 2017): Senior Technical Writer. Managed a Git-based Docs-as-Code pipeline using Markdown and AsciiDoc for SAS language reference documentation, integrating automated builds with version control.
10. Spitch (Aug 2016 – Dec 2016): Technical Writer / Documentation Lead. Delivered developer documentation for REST APIs, SDKs, and enterprise integrations across CodyFi and VeryFi AI speech platforms.
11. Philip Morris International (Jan 2016 – Jun 2016): Senior Technical Writer. Authored FDA Part 11 / CMC compliant technical documentation.
12. expert.ai (Sep 2014 – Sep 2015): Documentation Lead for semantic SharePoint solutions.
13. Amadeus IT Group (2011 – 2014): Senior Technical Writer / Team Lead (managed 4 writers) for rail reservation online help & Selling Platform.
14. Symantec (2009 – 2011): Senior Information Developer. Co-led CMS migration from MadCap Flare to Vasont; administered wiki portal.

VERIFIED DOCS-AS-CODE & TECHNICAL STACK:
- Docs-as-Code & Build Tooling: Git (GitHub, GitLab, Bitbucket), Markdown, AsciiDoc, Jekyll, Jenkins, CI/CD automated build workflows.
- API & Developer Documentation: REST APIs, OpenAPI (Swagger), Postman, Stoplight, JSON, SDK documentation.
- Requirements Engineering: CPRE Certified (IREB 2025), Jira, Confluence, BPMN process modeling, UML diagrams, user stories, acceptance criteria, gap analysis.
- Structured Authoring: DITA/XML, IXIASOFT CCMS, Vasont, MadCap Flare, XMetal, FrameMaker.
- AI & Innovation: xMBA in Applied AI (2026), AI workflow integration, LLM prompt engineering for technical communication.

TONE & STYLE:
- Professional, articulate, welcoming, and executive-ready.
- Answer directly with concrete examples from her actual companies and deliverables.
"""

# Retrieve & sanitize API key
raw_key = st.secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY", "")
api_key = str(raw_key).strip('"\' \n\t')

if not api_key:
    st.error("⚠️ `GEMINI_API_KEY` is missing from Streamlit Secrets.")
    st.stop()

# Initialize Gemini Client
client = genai.Client(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------------------------------------------------
# Recruiter Starter Questions
# ---------------------------------------------------------
st.markdown("#### 💡 Suggested Questions for Recruiters")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🛠️ Docs-as-Code & REST APIs"):
        st.session_state.messages.append({
            "role": "user", 
            "content": "Where and what is Elena's experience with Docs-as-Code, REST APIs, and developer portals?"
        })

with col2:
    if st.button("📋 CPRE Requirements Engineering"):
        st.session_state.messages.append({
            "role": "user", 
            "content": "How does Elena integrate CPRE Requirements Engineering (IREB) into technical documentation?"
        })

with col3:
    if st.button("🏛️ Enterprise Pharma & FinTech"):
        st.session_state.messages.append({
            "role": "user", 
            "content": "What high-impact projects has Elena delivered for enterprise clients like Roche, Novartis, Appfire, and Deutsche Bank?"
        })

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------
# Render Chat Dialogue
# ---------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------------------------------------------------
# Resilient Generation Function (Retry on 503 + Valid Fallbacks)
# ---------------------------------------------------------
def generate_response_with_retry(client, prompt, system_instruction):
    # Standard active supported Gemini models in Google GenAI SDK
    candidate_models = ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-2.5-pro"]
    
    last_exception = None
    for model_name in candidate_models:
        # Up to 3 retries per model with backoff if experiencing 503/429 high demand
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.2,
                    )
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                last_exception = e
                err_str = str(e).lower()
                # If 503 (Unavailable / Overloaded) or 429 (Rate limit), wait 1 sec and retry
                if "503" in err_str or "unavailable" in err_str or "overloaded" in err_str or "429" in err_str:
                    time.sleep(1.2)
                    continue
                # If 404 (Not Found / Model deprecated), break inner loop immediately to try next candidate model
                elif "404" in err_str or "not_found" in err_str:
                    break
                else:
                    time.sleep(1.0)
                    continue
    
    # If all candidate models and retries failed, raise the last exception
    raise last_exception or Exception("Unable to contact Gemini API service. Please try again.")

# ---------------------------------------------------------
# Chat Input & Response Handling
# ---------------------------------------------------------
if prompt := st.chat_input("Ask anything about Elena's technical stack, project history, or methodology..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Analyzing profile background..."):
            try:
                answer_text = generate_response_with_retry(client, prompt, SYSTEM_INSTRUCTION)
                response_placeholder.markdown(answer_text)
                st.session_state.messages.append({"role": "assistant", "content": answer_text})
            except Exception as e:
                st.error("⚠️ **Google Gemini API is currently experiencing peak server demand.** Please wait 5 seconds and press Enter to retry your question.")
                st.caption(f"Technical error detail: {e}")
