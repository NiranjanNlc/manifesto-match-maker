"""
Manifesto Matchmaker - Agentic UI with Gemini
Kaggle Capstone Project: Demonstrates AI Agent Capabilities
"""

import streamlit as st
import sqlite3
import uuid
import hashlib
import json
import os
from datetime import datetime

# Import the real agent
from agentic.agent.manifesto_agent import ManifestoAgent

# ============================================
# MOCK AGENT FOR DEMO (replace with real import)
# ============================================
class MockManifestoAgent:
    """Mock agent for UI testing without API key"""
    def __init__(self, api_key, db_path):
        self.user_context = {}
        self.conversation_history = []
    
    def update_user_context(self, key, value):
        self.user_context[key] = value
    
    def process_query(self, query, enable_planning=True):
        return f"[Mock Response] Processing: {query[:100]}..."

# ============================================
# CONFIGURATION
# ============================================

DB_PATH = 'manifesto_mvp.db'
CATEGORIES = ['economy', 'education', 'health', 'governance', 'localdev']

CATEGORY_LABELS = {
    'economy': 'Economy & Jobs',
    'education': 'Education',
    'health': 'Healthcare',
    'governance': 'Governance & Anti-corruption',
    'localdev': 'Local Development & Infrastructure'
}

PARTY_NAMES = {
    'NC': 'Nepali Congress',
    'UML': 'CPN-UML',
    'MAOIST': 'Maoist Centre',
    'RSP': 'Rastriya Swatantra Party'
}

# ============================================
# SESSION STATE & AGENT INITIALIZATION
# ============================================

def init_session():
    """Initialize session with agent"""
    if 'session_id' not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    
    if 'page' not in st.session_state:
        st.session_state.page = 'home'
    
    if 'user_data' not in st.session_state:
        st.session_state.user_data = {}
    
    if 'matches' not in st.session_state:
        st.session_state.matches = []
    
    if 'agent' not in st.session_state:
        # Initialize agent with API key from secrets or env
        def _secret(key: str):
            try:
                return st.secrets[key]
            except Exception:
                return None
        
        # Prefer environment first to avoid Streamlit secrets parsing error when file is missing
        pplx = os.getenv('PPLX_API_KEY') or _secret('PPLX_API_KEY')
        google = os.getenv('GOOGLE_API_KEY') or _secret('GOOGLE_API_KEY')
        api_key = pplx or google
        provider = 'Perplexity' if pplx else 'Gemini'
        
        if not api_key:
            st.sidebar.warning("⚠️ No PPLX_API_KEY or GOOGLE_API_KEY found (env or secrets). Using mock agent.")
            st.session_state.agent = MockManifestoAgent(None, DB_PATH)
        else:
            try:
                st.session_state.agent = ManifestoAgent(
                    api_key=api_key,
                    db_path=DB_PATH,
                    provider=('perplexity' if provider == 'Perplexity' else 'gemini')
                )
                st.sidebar.success(f"✅ Agent initialized ({provider})")
            except Exception as e:
                st.sidebar.error(f"Agent init failed: {e}")
                st.session_state.agent = MockManifestoAgent(None, DB_PATH)
    
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

# ============================================
# PAGE 1: HOME WITH AGENT INFO
# ============================================

def show_home():
    st.title("🤖 AI Manifesto Matchmaker Agent")
    st.subheader("Intelligent Political Analysis for Nepal's Elections")
    
    # Highlight Agent Capabilities (for Kaggle judges)
    st.info("""
    **🎯 Kaggle AI Agents Capstone Project**
    
    This agent demonstrates 4 core AI capabilities:
    1. **Tool Use & Orchestration** - Function calling to search manifestos, compute scores
    2. **Memory & Context** - Remembers your priorities across conversation
    3. **Multi-step Reasoning** - Plans complex queries before executing
    4. **Self-Evaluation** - Validates answer quality before responding
    """)
    
    st.markdown("""
    ### How it works
    
    Unlike traditional matching systems, this **AI Agent**:
    - 🧠 **Reasons** about your priorities in natural language
    - 🔧 **Uses tools** to search manifestos dynamically
    - 💭 **Remembers** your conversation context
    - ✅ **Self-corrects** by validating its own answers
    
    ---
    
    ### Supported Parties
    - Nepali Congress (NC)
    - CPN-UML
    - Maoist Centre
    - Rastriya Swatantra Party (RSP)
    
    ---
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎯 Start Guided Matching", type="primary", use_container_width=True):
            st.session_state.page = 'questionnaire'
            st.rerun()
    
    with col2:
        if st.button("💬 Chat with Agent", use_container_width=True):
            st.session_state.page = 'chat'
            st.rerun()
    
    with col3:
        if st.button("📚 Browse Manifestos", use_container_width=True):
            st.session_state.page = 'manifestos'
            st.rerun()
    
    # Agent status sidebar
    with st.sidebar:
        st.subheader("🤖 Agent Status")
        st.metric("Context Items", len(st.session_state.agent.user_context))
        st.metric("Conversations", len(st.session_state.agent.conversation_history) // 2)
        
        if st.button("🔄 Reset Agent Memory"):
            st.session_state.agent.user_context = {}
            st.session_state.agent.conversation_history = []
            st.success("Memory cleared!")

# ============================================
# PAGE 2: QUESTIONNAIRE (Builds Agent Context)
# ============================================

def show_questionnaire():
    st.title("📋 Build Your Political Profile")
    st.markdown("The agent will remember these preferences throughout your conversation.")
    
    with st.form("voter_questionnaire"):
        st.subheader("Priority Rankings")
        st.markdown("Rate importance (1 = Low, 5 = Critical)")
        
        priorities = {}
        
        for cat_key, cat_label in CATEGORY_LABELS.items():
            priorities[cat_key] = st.slider(
                cat_label,
                min_value=1,
                max_value=5,
                value=3,
                key=f"priority_{cat_key}"
            )
        
        st.markdown("---")
        st.subheader("Your Priorities in Your Words")
        
        top_issue = st.text_area(
            "What's the most important issue facing Nepal?",
            placeholder="e.g., Youth unemployment, infrastructure gaps, corruption...",
            max_chars=300,
            height=100
        )
        
        ideal_change = st.text_area(
            "What's ONE policy change you'd prioritize?",
            placeholder="e.g., Digital transparency in government contracts...",
            max_chars=300,
            height=100
        )
        
        st.markdown("---")
        
        submitted = st.form_submit_button("💾 Save to Agent Memory", type="primary", use_container_width=True)
        
        if submitted:
            if not top_issue.strip() or not ideal_change.strip():
                st.error("Please answer both questions.")
                return
            
            # Update agent context (Agent Capability #2: Memory)
            st.session_state.agent.update_user_context('priorities', priorities)
            st.session_state.agent.update_user_context('top_issue', top_issue.strip())
            st.session_state.agent.update_user_context('ideal_change', ideal_change.strip())
            
            st.session_state.user_data = {
                'priorities': priorities,
                'responses': {
                    'top_issue': top_issue.strip(),
                    'ideal_change': ideal_change.strip()
                }
            }
            
            st.success("✅ Profile saved to agent memory!")
            
            # Ask agent to compute matches using tools
            with st.spinner("🤖 Agent analyzing manifestos..."):
                query = f"""Based on my priorities ({', '.join(f'{k}:{v}' for k,v in priorities.items())}), 
                my top concern about '{top_issue[:100]}', and my desired change '{ideal_change[:100]}',
                compute match scores for all parties and recommend the top 2 matches with explanations."""
                
                # Agent processes query (Capabilities: Tool Use + Reasoning)
                response = st.session_state.agent.process_query(query, enable_planning=True)
                
                st.session_state.agent_recommendation = response
            
            st.session_state.page = 'results'
            st.rerun()
    
    if st.button("← Back"):
        st.session_state.page = 'home'
        st.rerun()

# ============================================
# PAGE 3: RESULTS (Agent-Driven)
# ============================================

def show_results():
    st.title("🎯 Agent Analysis Results")
    
    if 'agent_recommendation' not in st.session_state:
        st.warning("Please complete the questionnaire first.")
        if st.button("Start Questionnaire"):
            st.session_state.page = 'questionnaire'
            st.rerun()
        return
    
    # Display agent's recommendation
    st.markdown("### 🤖 Agent's Recommendation")
    st.info(st.session_state.agent_recommendation)
    
    # Show agent's reasoning trace
    with st.expander("🔍 See Agent's Reasoning Process"):
        st.markdown("**Context Used:**")
        st.json(st.session_state.agent.user_context)
        
        st.markdown("**Conversation History:**")
        for i, msg in enumerate(st.session_state.agent.conversation_history[-6:]):
            role = "You" if i % 2 == 0 else "Agent"
            st.markdown(f"**{role}:** {msg[:200]}...")
    
    st.markdown("---")
    
    # Interactive follow-up questions
    st.subheader("💬 Ask Follow-up Questions")
    
    follow_up = st.text_input(
        "Ask the agent anything about the matches:",
        placeholder="e.g., How does NC compare to RSP on corruption?"
    )
    
    if st.button("Ask Agent", type="primary"):
        if follow_up:
            with st.spinner("🤖 Agent thinking..."):
                response = st.session_state.agent.process_query(follow_up)
                st.success(response)
                st.session_state.chat_history.append({
                    'query': follow_up,
                    'response': response
                })
    
    # Show previous follow-ups
    if st.session_state.chat_history:
        with st.expander("Previous Questions"):
            for qa in st.session_state.chat_history[-3:]:
                st.markdown(f"**Q:** {qa['query']}")
                st.markdown(f"**A:** {qa['response']}")
                st.markdown("---")
    
    # Navigation
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💬 Open Chat Mode", use_container_width=True):
            st.session_state.page = 'chat'
            st.rerun()
    
    with col2:
        if st.button("📚 View Manifestos", use_container_width=True):
            st.session_state.page = 'manifestos'
            st.rerun()
    
    with col3:
        if st.button("🔄 Start Over", use_container_width=True):
            st.session_state.agent.user_context = {}
            st.session_state.agent.conversation_history = []
            st.session_state.user_data = {}
            st.session_state.chat_history = []
            st.session_state.page = 'home'
            st.rerun()

# ============================================
# PAGE 4: CHAT MODE (Free-form Agent Interaction)
# ============================================

def show_chat():
    st.title("💬 Chat with the Agent")
    st.markdown("Ask anything about parties, policies, or your matches.")
    
    # Chat interface
    chat_container = st.container()
    
    with chat_container:
        # Display conversation history
        for i, msg in enumerate(st.session_state.agent.conversation_history):
            role = "You" if i % 2 == 0 else "🤖 Agent"
            
            if i % 2 == 0:
                st.markdown(f"**{role}:** {msg}")
            else:
                st.info(f"**{role}:** {msg}")
    
    # Input area
    st.markdown("---")
    
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_area(
            "Your message:",
            height=100,
            placeholder="e.g., Which party focuses most on youth employment?"
        )
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            submitted = st.form_submit_button("Send", type="primary", use_container_width=True)
        
        with col2:
            enable_planning = st.checkbox("Use planning", value=True)
        
        if submitted and user_input.strip():
            with st.spinner("🤖 Agent processing..."):
                # Agent processes with full capabilities
                response = st.session_state.agent.process_query(
                    user_input.strip(),
                    enable_planning=enable_planning
                )
                
                st.rerun()
    
    # Sidebar with context info
    with st.sidebar:
        st.subheader("💭 Current Context")
        
        if st.session_state.agent.user_context:
            st.json(st.session_state.agent.user_context)
        else:
            st.info("No context set. Complete questionnaire to build profile.")
        
        if st.button("Clear Chat History"):
            st.session_state.agent.conversation_history = []
            st.rerun()
    
    # Navigation
    if st.button("← Back to Results" if 'agent_recommendation' in st.session_state else "← Back to Home"):
        st.session_state.page = 'results' if 'agent_recommendation' in st.session_state else 'home'
        st.rerun()

# ============================================
# PAGE 5: MANIFESTOS (Agent-Enhanced)
# ============================================

def show_manifestos():
    st.title("📚 Party Manifestos (Agent-Enhanced)")
    
    selected_party = st.selectbox(
        "Select Party",
        options=list(PARTY_NAMES.keys()),
        format_func=lambda x: PARTY_NAMES[x]
    )
    
    # Agent-powered summary
    st.markdown("### 🤖 Ask Agent About This Party")
    
    query = st.text_input(
        "What do you want to know?",
        placeholder=f"e.g., What does {PARTY_NAMES[selected_party]} say about healthcare?"
    )
    
    if st.button("Ask", type="primary"):
        if query:
            with st.spinner("🤖 Searching manifestos..."):
                response = st.session_state.agent.process_query(
                    f"For {PARTY_NAMES[selected_party]}: {query}"
                )
                st.success(response)
    
    st.markdown("---")
    
    # Traditional manifesto display
    st.subheader(f"{PARTY_NAMES[selected_party]} Manifesto")
    
    tabs = st.tabs([CATEGORY_LABELS[cat] for cat in CATEGORIES])
    
    for i, cat in enumerate(CATEGORIES):
        with tabs[i]:
            # Fetch from DB
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT summary FROM manifestos 
                WHERE party_code = ? AND category = ?
            """, (selected_party, cat))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                st.markdown(result[0])
            else:
                st.info("No data available for this category yet.")
    
    if st.button("← Back"):
        st.session_state.page = 'home'
        st.rerun()

# ============================================
# MAIN APP
# ============================================

def main():
    st.set_page_config(
        page_title="AI Manifesto Matchmaker",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .stButton>button {
        height: 3em;
    }
    .stAlert {
        padding: 1.5em;
    }
    </style>
    """, unsafe_allow_html=True)
    
    init_session()
    
    # Routing
    if st.session_state.page == 'home':
        show_home()
    elif st.session_state.page == 'questionnaire':
        show_questionnaire()
    elif st.session_state.page == 'results':
        show_results()
    elif st.session_state.page == 'chat':
        show_chat()
    elif st.session_state.page == 'manifestos':
        show_manifestos()
    
    # Footer
    st.markdown("---")
    st.caption("""
    🎯 **Kaggle AI Agents Capstone Project** | Built with Gemini API & Google AI
    
    Demonstrates: Tool Use • Memory • Multi-step Reasoning • Self-Evaluation
    """)

if __name__ == "__main__":
    main()