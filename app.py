# app.py - COMPLETE STREAMLIT APPLICATION WITH LLM
"""
Complete Streamlit application with LLM integration.
Ready to use for code question answering.
"""

import streamlit as st
import os
from dotenv import load_dotenv
from rag import RAGPipeline
import streamlit.components.v1 as components

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Codebase RAG",
    page_icon="🤖",
    layout="wide"
)


st.markdown("""
<style>
    .main { max-width: 100%; padding: 1rem 2rem; }
    .stChatMessage {
        border-radius: 10px;
        padding: 1rem;
        border: 1px solid rgba(49, 51, 63, 0.2);
    }
    h1 { text-align: center; color: #2196F3; }
</style>
""", unsafe_allow_html=True)



def render_mermaid(mermaid_code, height=900):
    """Render Mermaid diagram."""
    mermaid_code = mermaid_code.strip()
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
        <style>
            html, body {{ margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: #f8f9fa; }}
            #container {{ width: 100vw; height: 100vh; padding: 20px; box-sizing: border-box; }}
            .mermaid {{ width: 100%; height: 100%; }}
            .mermaid svg {{ width: 100% !important; height: 100% !important; max-width: 100% !important; max-height: 100% !important; display: block; }}
            .mermaid text {{ font-size: 18px !important; font-weight: 600; font-family: Arial, sans-serif; }}
            .mermaid .node rect, .mermaid .node polygon, .mermaid .node circle {{ stroke-width: 3px; }}
            .mermaid .edgePath path {{ stroke-width: 3px; }}
        </style>
    </head>
    <body>
        <div id="container"><pre class="mermaid">{mermaid_code}</pre></div>
        <script>
            mermaid.initialize({{ startOnLoad: true, theme: "default", securityLevel: "loose",
                flowchart: {{ useMaxWidth: true, htmlLabels: true, nodeSpacing: 120, rankSpacing: 120, padding: 20 }} }});
        </script>
    </body>
    </html>
    """
    components.html(html, height=height, scrolling=False)


# LLM Options
LLM_OPTIONS = {
    "Claude Sonnet 4.5 (Best)": ("claude", "claude-sonnet-4-20250514"),
    "GPT-4o": ("openai", "gpt-4o"),
    "Gemini 2.0 Flash": ("gemini", "gemini-2.0-flash-exp"),
    "Qwen2.5-Coder 32B": ("qwen", "qwen2.5-coder-32b-instruct"),
    "DeepSeek-V3": ("deepseek", "deepseek-chat"),
}

# Initialize session state
if 'rag' not in st.session_state:
    st.session_state.rag = None
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'current_llm' not in st.session_state:
    st.session_state.current_llm = "Claude Sonnet 4.5 (Best)"

# Header
st.title("🤖 Codebase RAG Assistant")

# Create layout
col_sidebar, col_main = st.columns([1, 4])

# Sidebar
with col_sidebar:
    st.header("⚙️ Settings")

    # LLM Selection
    st.subheader("LLM Provider")
    selected_llm = st.selectbox(
        "Choose Model",
        options=list(LLM_OPTIONS.keys()),
        index=list(LLM_OPTIONS.keys()).index(st.session_state.current_llm),
        label_visibility="collapsed"
    )

    provider, model = LLM_OPTIONS[selected_llm]

    # Show current LLM if initialized
    if st.session_state.rag:
        config = st.session_state.rag.get_config()
        st.success(f"✓ Using {config['llm_provider']}")

    # Switch LLM button
    if st.button("🔄 Switch LLM", use_container_width=True):
        if st.session_state.rag:
            try:
                st.session_state.rag.switch_llm(provider, model)
                st.session_state.current_llm = selected_llm
                st.success(f"✓ Switched to {provider}")
                st.rerun()
            except Exception as e:
                st.error(f"❌ {str(e)}")
        else:
            st.warning("⚠️ Initialize RAG first")

    st.markdown("---")

    # Repository Management
    st.header("📚 Repositories")

    if st.button("🔄 Refresh List", use_container_width=True):
        st.rerun()

    # Initialize RAG if not done
    if not st.session_state.rag:
        try:
            provider, model = LLM_OPTIONS[selected_llm]
            st.session_state.rag = RAGPipeline(
                llm_provider=provider,
                llm_model=model
            )
            st.success("✓ RAG initialized")
        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.info("💡 Set API keys in .env file")

    # List existing repositories
    if st.session_state.rag:
        existing_repos = st.session_state.rag.list_repositories()

        if existing_repos:
            st.write("**Indexed Repos:**")
            for repo in existing_repos:
                col1, col2 = st.columns([3, 1])
                with col1:
                    if st.button(f"📦 {repo}", key=f"load_{repo}", use_container_width=True):
                        if st.session_state.rag.load_repository(repo):
                            st.session_state.messages = []
                            st.success(f"✓ Loaded {repo}")
                            st.rerun()
                with col2:
                    if st.button("🗑️", key=f"del_{repo}"):
                        if st.session_state.rag.delete_repository(repo):
                            st.success("✓ Deleted")
                            st.rerun()
        else:
            st.info("No repos indexed yet")

# Main area
with col_main:
    st.markdown("---")

    # Repository input
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        repo_url = st.text_input(
            "GitHub Repository URL",
            placeholder="https://github.com/user/repo",
            label_visibility="collapsed"
        )
    with col2:
        index_btn = st.button("🚀 Index", type="primary", use_container_width=True)
    with col3:
        force_reindex = st.checkbox("Force Re-index")

    # Index repository
    if index_btn and repo_url:
        if not st.session_state.rag:
            st.error("⚠️ Initialize RAG first (check sidebar)")
        else:
            with st.spinner("⏳ Indexing repository..."):
                try:
                    st.session_state.rag.index_repository(repo_url, force_reindex)
                    st.success("✅ Repository indexed!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ {str(e)}")

    # Show current repo
    if st.session_state.rag and st.session_state.rag.current_repo:
        config = st.session_state.rag.get_config()
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"📦 Current: **{config['current_repo']}**")
        with col2:
            st.info(f"🤖 LLM: **{config['llm_provider']}**")

    # Advanced settings
        with st.expander("⚙️ Advanced Settings"):
            col1, col2 = st.columns(2)
            with col1:
                n_chunks = st.slider("Code chunks to retrieve", 5, 30, 15)
            with col2:
                diagram_height = st.slider("Diagram height", 600, 1200, 800, step=50)
    else:
        n_chunks = 15
        diagram_height = 800

    st.markdown("---")

    # Chat area
    if not st.session_state.rag:
        st.warning("👆 Initializing RAG... (check sidebar for status)")
    elif not st.session_state.rag.current_repo:
        st.warning("👆 Index or load a repository to start asking questions")
    else:
        # Display messages
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                if msg.get("content"):
                    st.markdown(msg["content"])
                if msg.get("diagram"):
                    st.markdown("---")
                    st.markdown("### 📊 Diagram")
                    render_mermaid(msg["diagram"], height=diagram_height)

        # Chat input
        prompt = st.chat_input("Ask about the codebase...")

        if prompt:
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.spinner("🤔 Thinking..."):
                try:
                    # Get answer from RAG pipeline
                    result = st.session_state.rag.answer_question(prompt, n_chunks)

                    # Add assistant message
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result['answer'],
                        "diagram": result.get('mermaid_diagram')
                    })

                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    # Show detailed error in expander
                    with st.expander("Error Details"):
                        st.code(str(e))

    # Clear button
    if st.session_state.messages:
        st.markdown("---")
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            if st.session_state.rag:
                st.session_state.rag.clear_conversation()
            st.rerun()

# Footer
st.markdown("---")
if st.session_state.rag:
    config = st.session_state.rag.get_config()
    st.caption(f"💾 Storage: {config['persist_dir']} | 📚 Indexed repos: {config['indexed_repos']}")
