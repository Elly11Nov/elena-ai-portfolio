import os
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
# Animated Dotted Blue Fish Constellation Background (Pure CSS + SVG)
# ---------------------------------------------------------
st.markdown("""
    <style>
    /* Main App Container */
    .stApp {
        background-color: #F8FAFC;
        position: relative;
        overflow-x: hidden;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }

    /* Fixed Background Layer for Swimming Dotted Fish */
    .fish-bg-container {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }

    /* Primary Swimming Fish Animation */
    @keyframes swimFish1 {
        0% {
            transform: translate(-250px, 15vh) scale(0.9) rotate(2deg);
            opacity: 0;
        }
        10% { opacity: 0.85; }
        50% {
            transform: translate(45vw, 25vh) scale(1.05) rotate(-3deg);
            opacity: 0.95;
        }
        90% { opacity: 0.85; }
        100% {
            transform: translate(105vw, 12vh) scale(0.9) rotate(2deg);
            opacity: 0;
        }
    }

    /* Secondary Swimming Fish Animation (Deeper layer, slower) */
    @keyframes swimFish2 {
        0% {
            transform: translate(105vw, 65vh) scale(-0.7, 0.7) rotate(-2deg);
            opacity: 0;
        }
        15% { opacity: 0.6; }
        50% {
            transform: translate(50vw, 55vh) scale(-0.8, 0.8) rotate(3deg);
            opacity: 0.75;
        }
        85% { opacity: 0.6; }
        100% {
            transform: translate(-250px, 70vh) scale(-0.7, 0.7) rotate(-2deg);
            opacity: 0;
        }
    }

    /* Tail Wiggle Animation */
    @keyframes tailWiggle {
        0%, 100% { transform: rotate(0deg); }
        50% { transform: rotate(10deg); }
    }

    .fish-svg-1 {
        position: absolute;
        width: 240px;
        height: 140px;
        animation: swimFish1 22s linear infinite;
        filter: drop-shadow(0 0 8px rgba(56, 189, 248, 0.65));
    }

    .fish-svg-2 {
        position: absolute;
        width: 180px;
        height: 110px;
        animation: swimFish2 32s linear infinite;
        animation-delay: 5s;
        filter: drop-shadow(0 0 6px rgba(14, 165, 233, 0.5));
    }

    .fish-tail {
        transform-origin: 145px 50px;
        animation: tailWiggle 1.6s ease-in-out infinite;
    }

    /* Ambient Blue Background Dots */
    @keyframes ambientFloat {
        0%, 100% { background-position: 0 0, 30px 30px; }
        50% { background-position: 20px 40px, -10px 10px; }
    }

    .stApp {
        background-image: 
            radial-gradient(rgba(56, 189, 248, 0.25) 1.8px, transparent 1.8px),
            radial-gradient(rgba(14, 165, 233, 0.18) 2px, transparent 2px);
        background-size: 50px 50px, 90px 90px;
        animation: ambientFloat 25s ease-in-out infinite;
    }

    /* Hero Card Styling */
    .hero-card {
        background: rgba(255, 255, 255, 0.93);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid #E2E8F0;
        border-top: 4px solid #0284C7;
        border-radius: 16px;
        padding: 2.2rem 2.5rem;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.04), 0 8px 10px -6px rgba(0, 0, 0, 0.02);
        position: relative;
        z-index: 1;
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
    .badge-container {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin-top: 1rem;
    }
    .badge {
        background-color: #F0F9FF;
        color: #0369A1;
        font-size: 0.82rem;
        font-weight: 600;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        border: 1px solid #BAE6FD;
    }

    /* Starter Question Buttons */
    .stButton>button {
        background-color: rgba(255, 255, 255, 0.93);
        backdrop-filter: blur(8px);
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
        position: relative;
        z-index: 1;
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
        background-color: rgba(255, 255, 255, 0.95);
        border-right: 1px solid #E2E8F0;
        z-index: 2;
    }
    </style>

    <!-- Animated Dotted Blue Fish Constellation Layer -->
    <div class="fish-bg-container">
        <!-- Fish 1 (Main Blue Dotted Fish) -->
        <svg class="fish-svg-1" viewBox="0 0 200 100" xmlns="http://www.w3.org/2000/svg">
            <!-- Constellation Lines -->
            <path d="M 15,50 L 40,25 L 80,18 L 120,30 L 145,50 L 120,70 L 80,82 L 40,75 Z" stroke="rgba(56, 189, 248, 0.45)" stroke-width="1.2" fill="none"/>
            <path d="M 40,25 L 80,50 L 120,30" stroke="rgba(56, 189, 248, 0.35)" stroke-width="1" fill="none"/>
            <path d="M 40,75 L 80,50 L 120,70" stroke="rgba(56, 189, 248, 0.35)" stroke-width="1" fill="none"/>
            <path d="M 15,50 L 80,50 L 145,50" stroke="rgba(56, 189, 248, 0.4)" stroke-width="1" fill="none"/>
            <!-- Dorsal Fin Lines -->
            <path d="M 60,20 L 75,5 L 95,15" stroke="rgba(56, 189, 248, 0.45)" stroke-width="1.2" fill="none"/>
            <!-- Pectoral Fin Lines -->
            <path d="M 65,72 L 75,90 L 90,80" stroke="rgba(56, 189, 248, 0.45)" stroke-width="1.2" fill="none"/>

            <!-- Tail Group (Animated Wiggle) -->
            <g class="fish-tail">
                <path d="M 145,50 L 180,20 L 170,50 L 185,80 Z" stroke="rgba(56, 189, 248, 0.55)" stroke-width="1.2" fill="rgba(56, 189, 248, 0.1)"/>
                <!-- Tail Blue Dots -->
                <circle cx="180" cy="20" r="3.5" fill="#38BDF8"/>
                <circle cx="170" cy="50" r="3" fill="#0284C7"/>
                <circle cx="185" cy="80" r="3.5" fill="#38BDF8"/>
                <circle cx="162" cy="35" r="2.5" fill="#7DD3FC"/>
                <circle cx="165" cy="65" r="2.5" fill="#7DD3FC"/>
            </g>

            <!-- Main Body Blue Dots -->
            <circle cx="15" cy="50" r="4.5" fill="#38BDF8"/> <!-- Nose Dot -->
            <circle cx="40" cy="25" r="3.5" fill="#0284C7"/>
            <circle cx="80" cy="18" r="4" fill="#38BDF8"/>
            <circle cx="120" cy="30" r="3.5" fill="#0284C7"/>
            <circle cx="145" cy="50" r="4" fill="#38BDF8"/> <!-- Tail Joint -->
            <circle cx="120" cy="70" r="3.5" fill="#0284C7"/>
            <circle cx="80" cy="82" r="4" fill="#38BDF8"/>
            <circle cx="40" cy="75" r="3.5" fill="#0284C7"/>
            
            <!-- Eye & Interior Dots -->
            <circle cx="45" cy="40" r="3" fill="#60A5FA"/>
            <circle cx="80" cy="50" r="4" fill="#38BDF8"/>
            
            <!-- Fin Dots -->
            <circle cx="75" cy="5" r="3" fill="#7DD3FC"/>
            <circle cx="95" cy="15" r="2.5" fill="#38BDF8"/>
            <circle cx="75" cy="90" r="3" fill="#7DD3FC"/>
            <circle cx="90" cy="80" r="2.5" fill="#38BDF8"/>
        </svg>

        <!-- Fish 2 (Secondary Swimming Background Fish) -->
        <svg class="fish-svg-2" viewBox="0 0 200 100" xmlns="http://www.w3.org/2000/svg">
            <path d="M 15,50 L 40,25 L 80,18 L 120,30 L 145,50 L 120,70 L 80,82 L 40,75 Z" stroke="rgba(14, 165, 233, 0.4)" stroke-width="1.2" fill="none"/>
            <path d="M 15,50 L 80,50 L 145,50" stroke="rgba(14, 165, 233, 0.35)" stroke-width="1" fill="none"/>
            <g class="fish-tail">
                <path d="M 145,50 L 180,20 L 170,50 L 185,80 Z" stroke="rgba(14, 165, 233, 0.45)" stroke-width="1.2" fill="none"/>
                <circle cx="180" cy="20" r="3" fill="#38BDF8"/>
                <circle cx="185" cy="80" r="3" fill="#38BDF8"/>
            </g>
            <circle cx="15" cy="50" r="4" fill="#38BDF8"/>
            <circle cx="40" cy="25" r="3" fill="#0284C7"/>
            <circle cx="80" cy="18" r="3.5" fill="#38BDF8"/>
            <circle cx="145" cy="50" r="3.5" fill="#38BDF8"/>
            <circle cx="80" cy="82" r="3.5" fill="#38BDF8"/>
            <circle cx="80" cy="50" r="3.5" fill="#0284C7"/>
        </svg>
    </div>
""", unsafe_allow_html=True)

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
    st.markdown("🔗 **LinkedIn:** [elenaamandolabasel]([suspicious link removed])")
    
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
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.2,
                    )
                )
                response_placeholder.markdown(response.text)
                st.session_state.messages.append({"role": "assistant", "content": response.text})
            except Exception as e:
                st.error(f"⚠️ **Gemini API Error:** {e}")
