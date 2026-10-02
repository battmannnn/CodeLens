import gc
from urllib.parse import urlparse

import streamlit as st

from backend.ingestion.github_loader import clone_github_repository
from backend.ingestion.indexer import index_repository
from backend.rag.rag_pipeline import RAGPipeline


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CodeLens",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ---------- Global ---------- */

    .stApp {
        background-color: #ffffff;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    /* ---------- Sidebar ---------- */

    section[data-testid="stSidebar"] {
        background-color: #f8fafc;
        border-right: 1px solid #e5e7eb;
    }

    /* ---------- Headers ---------- */

    h1 {
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    h2, h3 {
        font-weight: 650;
    }

    /* ---------- Metrics ---------- */

    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e5e7eb;
        padding: 1rem;
        border-radius: 12px;
    }

    /* ---------- Buttons ---------- */

    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    /* ---------- Chat ---------- */

    div[data-testid="stChatMessage"] {
        border-radius: 12px;
        margin-bottom: 0.75rem;
    }

    /* ---------- Info boxes ---------- */

    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HELPERS
# ============================================================

def is_valid_github_url(url: str) -> bool:
    """
    Validate whether the supplied URL looks like a GitHub repository URL.
    """

    try:
        parsed = urlparse(url.strip())

        return (
            parsed.scheme in {"http", "https"}
            and parsed.netloc.lower() == "github.com"
            and len(parsed.path.strip("/").split("/")) >= 2
        )

    except Exception:
        return False


@st.cache_resource
def load_pipeline():
    """
    Create and cache the RAG pipeline.

    Qdrant and the embedding model are loaded only when needed.
    """
    return RAGPipeline()


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "repo_id" not in st.session_state:
    st.session_state.repo_id = None

if "repo_path" not in st.session_state:
    st.session_state.repo_path = None

if "repo_url" not in st.session_state:
    st.session_state.repo_url = None

if "indexed_chunks" not in st.session_state:
    st.session_state.indexed_chunks = 0


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🔍 CodeLens")

    st.caption("AI-powered software repository intelligence")

    st.divider()

    st.subheader("Repository")

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/user/repository",
        value=st.session_state.repo_url or "",
    )

    analyze_button = st.button(
        "🚀 Analyze Repository",
        use_container_width=True,
        type="primary",
    )

    if analyze_button:

        if not repo_url.strip():

            st.error("Please enter a GitHub repository URL.")

        elif not is_valid_github_url(repo_url):

            st.error(
                "Please enter a valid GitHub repository URL."
            )

        else:

            try:

                with st.spinner(
                    "Cloning and indexing repository..."
                ):

                    # Clear cached pipeline before indexing.
                    # This prevents Qdrant from being opened by
                    # multiple clients simultaneously.
                    load_pipeline.clear()
                    gc.collect()

                    repo_path, repo_id = clone_github_repository(
                        repo_url=repo_url.strip()
                    )

                    indexed_chunks = index_repository(
                        repo_path=repo_path,
                        repo_id=repo_id,
                    )

                    st.session_state.repo_url = repo_url.strip()
                    st.session_state.repo_path = repo_path
                    st.session_state.repo_id = repo_id
                    st.session_state.indexed_chunks = indexed_chunks

                    # Start a fresh conversation for the new repository.
                    st.session_state.messages = []

                st.success(
                    "Repository analyzed successfully."
                )

            except Exception as error:

                st.error(
                    f"Repository analysis failed:\n\n{error}"
                )

    st.divider()

    st.subheader("System Status")

    if st.session_state.repo_id:

        st.success("Repository indexed")

        st.caption(
            f"Repository ID: "
            f"{st.session_state.repo_id}"
        )

        st.caption(
            f"Indexed chunks: "
            f"{st.session_state.indexed_chunks}"
        )

    else:

        st.info(
            "No repository is currently active."
        )

    st.divider()

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True,
    ):

        st.session_state.messages = []

        st.rerun()


# ============================================================
# MAIN HEADER
# ============================================================

st.title("🔍 CodeLens")

st.markdown(
    "### AI-powered software repository understanding"
)

st.caption(
    "Analyze a GitHub repository and ask questions about its codebase."
)


# ============================================================
# TOP METRICS
# ============================================================

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Repository",
        "Active"
        if st.session_state.repo_id
        else "None",
    )

with col2:

    st.metric(
        "Indexed Chunks",
        st.session_state.indexed_chunks,
    )

with col3:

    st.metric(
        "Engine",
        "RAG + AST",
    )


# ============================================================
# ACTIVE REPOSITORY
# ============================================================

if st.session_state.repo_id:

    st.divider()

    st.subheader("Active Repository")

    st.info(
        f"📦 **{st.session_state.repo_url}**\n\n"
        f"Repository ID: `{st.session_state.repo_id}`"
    )


# ============================================================
# QUICK QUESTIONS
# ============================================================

if st.session_state.repo_id:

    st.divider()

    st.subheader("Quick Questions")

    quick_col1, quick_col2, quick_col3 = st.columns(3)

    with quick_col1:

        if st.button(
            "📦 What classes are present?",
            use_container_width=True,
        ):

            st.session_state.quick_question = (
                "What classes are present?"
            )

    with quick_col2:

        if st.button(
            "⚙️ How does RAGPipeline work?",
            use_container_width=True,
        ):

            st.session_state.quick_question = (
                "How does RAGPipeline work?"
            )

    with quick_col3:

        if st.button(
            "📄 What files are present?",
            use_container_width=True,
        ):

            st.session_state.quick_question = (
                "What files are present?"
            )


# ============================================================
# DISPLAY EXISTING CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ============================================================
# CHAT INPUT
# ============================================================

question = st.chat_input(
    "Ask anything about the repository..."
)


# Support quick-question buttons.
if "quick_question" in st.session_state:

    if not question:

        question = st.session_state.quick_question

    del st.session_state.quick_question


# ============================================================
# PROCESS QUESTION
# ============================================================

if question:

    # --------------------------------------------------------
    # Ensure repository exists
    # --------------------------------------------------------

    if not st.session_state.repo_id:

        st.warning(
            "Please analyze a GitHub repository first."
        )

        st.stop()

    # --------------------------------------------------------
    # Add user message
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):

        st.markdown(question)

    # --------------------------------------------------------
    # Generate answer
    # --------------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner("Analyzing repository..."):

            try:

                pipeline = load_pipeline()

                answer = pipeline.ask(
                    question=question,
                    repo_id=st.session_state.repo_id,
                    repo_path=st.session_state.repo_path,
                )

                st.markdown(answer)

                # ------------------------------------------------
                # Evidence
                # ------------------------------------------------

                if pipeline.last_context:

                    with st.expander(
                        "🔎 View retrieved evidence"
                    ):

                        st.code(
                            pipeline.last_context,
                            language="text",
                        )

                # Save assistant response.
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                    }
                )

            except Exception as error:

                error_message = (
                    "Something went wrong while "
                    f"analyzing the repository:\n\n{error}"
                )

                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message,
                    }
                )


# ============================================================
# EMPTY STATE
# ============================================================

if (
    not st.session_state.messages
    and not st.session_state.repo_id
):

    st.divider()

    st.info(
        "👋 **Welcome to CodeLens**\n\n"
        "Enter a GitHub repository URL in the sidebar "
        "to start analyzing a codebase."
    )

elif (
    not st.session_state.messages
    and st.session_state.repo_id
):

    st.divider()

    st.info(
        "Repository indexed successfully. "
        "Ask a question about the codebase above."
    )