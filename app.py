
# ==========================================
# TEJTU AI - Complete Streamlit Application
# Login + Multi Agent + SQLite + PDF RAG
# ==========================================
import os
import streamlit as st

if "GROQ_API_KEY" in st.secrets:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

from tejtu import ask_agent, AGENTS

from database import (
    create_table,
    save_message,
    get_messages,
    clear_messages
)

from auth import register_user, login_user

from rag import (
    upload_pdf,
    get_pdf_context,
    get_user_documents
)


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="TEJTU AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

create_table()


# ==========================================
# 2. SESSION STATE
# ==========================================

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "question_count" not in st.session_state:
    st.session_state.question_count = 0


# ==========================================
# 3. CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: white;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #55c2ff;
    text-align: center;
    margin-bottom: 0;
}

.sub-title {
    text-align: center;
    color: #aab4c3;
    font-size: 15px;
    margin-bottom: 25px;
}

.welcome-box {
    background: #192333;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #31445e;
    margin-bottom: 20px;
}

section[data-testid="stSidebar"] {
    background-color: #111927;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. LOGIN AND REGISTRATION
# ==========================================

if st.session_state.current_user is None:

    st.markdown(
        '<div class="main-title">🤖 TEJTU AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">'
        'AI AGENT • SMARTER TOGETHER'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        "<h2 style='text-align:center;'>Welcome to TEJTU AI</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:#aab4c3;'>"
        "Login or create your account to continue."
        "</p>",
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 2, 1])

    with center:

        login_tab, register_tab = st.tabs(
            ["🔐 Login", "📝 Register"]
        )

        with login_tab:

            st.subheader("Login to your account")

            with st.form("login_form"):

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login_button = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_button:

                    if not username or not password:
                        st.error("Please enter username and password.")

                    else:
                        user = login_user(username, password)

                        if user:

                            st.session_state.current_user = user

                            st.session_state.messages = get_messages(
                                user["id"]
                            )

                            st.session_state.question_count = sum(
                                1
                                for message in st.session_state.messages
                                if message["role"] == "user"
                            )

                            st.success("Login successful!")
                            st.rerun()

                        else:
                            st.error("Invalid username or password.")

        with register_tab:

            st.subheader("Create a new account")

            with st.form("register_form"):

                new_username = st.text_input("Create Username")

                new_password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if register_button:

                    if not new_username or not new_password:
                        st.error("Please fill in all fields.")

                    elif new_password != confirm_password:
                        st.error("Passwords do not match.")

                    else:
                        success, message = register_user(
                            new_username,
                            new_password
                        )

                        if success:
                            st.success(message)
                            st.info("Please open the Login tab.")

                        else:
                            st.error(message)

    st.stop()


# ==========================================
# 5. LOGGED-IN USER
# ==========================================

current_user = st.session_state.current_user
user_id = current_user["id"]

if "messages" not in st.session_state:
    st.session_state.messages = get_messages(user_id)


# ==========================================
# 6. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🤖 TEJTU AI")
    st.caption("AI AGENT • SMARTER TOGETHER")

    st.divider()

    st.write(f"👤 Welcome, **{current_user['username']}**")

    if st.button("🚪 Logout", use_container_width=True):

        st.session_state.current_user = None
        st.session_state.messages = []
        st.session_state.question_count = 0

        st.rerun()

    st.divider()

    # AGENT SETTINGS

    st.subheader("⚙️ Agent Settings")

    agent_options = ["Auto"] + list(AGENTS.keys())

    selected_agent = st.selectbox(
        "Select Your AI Agent",
        options=agent_options,
        index=0
    )

    st.info(
        "Auto: Team handles your question.\n\n"
        "Individual mode: Selected agent handles your question."
    )

    st.divider()

    # PDF UPLOAD SECTION

    st.subheader("📚 PDF Knowledge Base")

    with st.form("pdf_upload_form"):

        uploaded_pdf = st.file_uploader(
            "Upload your PDF",
            type=["pdf"],
            help="Upload a text-based PDF document."
        )

        upload_button = st.form_submit_button(
            "📤 Upload PDF",
            use_container_width=True
        )

        if upload_button:

            if uploaded_pdf is None:
                st.warning("Please select a PDF first.")

            else:
                with st.spinner("Processing your PDF..."):

                    try:
                        success, message = upload_pdf(
                            uploaded_pdf,
                            user_id
                        )

                        if success:
                            st.success(message)
                        else:
                            st.error(message)

                    except Exception as error:
                        st.error(f"PDF upload failed: {error}")

    # DISPLAY USER DOCUMENTS

    st.markdown("**📂 Your Uploaded PDFs**")

    user_documents = get_user_documents(user_id)

    if user_documents:

        for document in user_documents:
            st.caption(f"📄 {document}")

    else:
        st.caption("No PDFs uploaded yet.")

    st.divider()

    # PDF QUESTION MODE

    use_pdf_mode = st.checkbox(
        "🔎 Ask questions from my PDFs",
        value=False,
        key="use_pdf_mode"
    )

    if use_pdf_mode and not user_documents:
        st.warning("Upload a PDF before using PDF question mode.")

    st.divider()

    # CHAT STATISTICS

    st.subheader("📊 Chat Statistics")

    st.metric(
        "Questions Asked",
        st.session_state.question_count
    )

    st.metric(
        "Messages",
        len(st.session_state.messages)
    )

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):

        clear_messages(user_id)

        st.session_state.messages = []
        st.session_state.question_count = 0

        st.rerun()

    st.divider()

    st.caption("TEJTU AI | Intelligent Assistant")


# ==========================================
# 7. MAIN HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🤖 TEJTU AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Your Intelligent Multi-Agent Assistant'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# 8. WELCOME SECTION
# ==========================================

if len(st.session_state.messages) == 0:

    st.markdown("""
    <div class="welcome-box">
        <h3>👋 Welcome to TEJTU AI!</h3>
        <p>
            Your smart AI assistant powered by multiple specialized agents.
            Ask questions, learn new things, upload PDFs, research topics,
            write code, and much more.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🚀 Available AI Agents")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("🔍 **Research**")
        st.caption("Web research and information")

        st.markdown("💻 **Coding**")
        st.caption("Programming and debugging")

        st.markdown("📚 **Study**")
        st.caption("Learning and exam preparation")

        st.markdown("🌐 **Language**")
        st.caption("Translation")

        st.markdown("✉️ **Email**")
        st.caption("Professional emails")

    with col2:
        st.markdown("💰 **Finance**")
        st.caption("Financial information")

        st.markdown("⚖️ **Law**")
        st.caption("General legal information")

        st.markdown("🏥 **Health**")
        st.caption("General health information")

        st.markdown("📰 **News**")
        st.caption("Latest news and events")

    with col3:
        st.markdown("▶️ **YouTube**")
        st.caption("YouTube assistance")

        st.markdown("🛍️ **Shopping**")
        st.caption("Product research")

        st.markdown("🎵 **Lyrics**")
        st.caption("Original song lyrics")

        st.markdown("✍️ **Creative Writing**")
        st.caption("Stories, poems and ideas")


# ==========================================
# 9. DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "assistant":
            st.caption(
                f"Agent: {message.get('agent', 'TEJTU AI')}"
            )

        st.markdown(message["content"])


# ==========================================
# 10. CHAT INPUT
# ==========================================

question = st.chat_input("Ask TEJTU AI anything...")


# ==========================================
# 11. PROCESS QUESTION + PDF RAG
# ==========================================

if question:

    active_agent = selected_agent

    save_message(
        user_id=user_id,
        role="user",
        content=question,
        agent=active_agent
    )

    st.session_state.messages.append({
        "role": "user",
        "content": question,
        "agent": active_agent
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "🤖 TEJTU is thinking... Please wait"
        ):

            try:

                # PDF QUESTION MODE

                if use_pdf_mode:

                    context = get_pdf_context(
                        question,
                        user_id
                    )

                    if not context:

                        response = (
                            "I couldn't find relevant information "
                            "about this question in your uploaded PDFs. "
                            "Please try another question or upload "
                            "a relevant document."
                        )

                    else:

                        pdf_prompt = f"""
You are TEJTU AI, an intelligent document assistant.

Answer the user's question using ONLY the PDF context below.

Rules:
1. Use the supplied PDF context as your source.
2. Do not invent facts that are not in the context.
3. If the answer is not available in the context, clearly say so.
4. Explain the answer in simple and clear language.
5. Do not pretend to have read information that is not supplied.

PDF CONTEXT:
{context}

USER QUESTION:
{question}

Provide a helpful answer based on the PDF context.
"""

                        response = ask_agent(
                            pdf_prompt,
                            active_agent
                        )

                else:

                    # NORMAL MULTI-AGENT MODE

                    response = ask_agent(
                        question,
                        active_agent
                    )

            except Exception as error:

                response = (
                    "Sorry! Something went wrong while processing "
                    f"your question.\n\nError: {error}"
                )

        if use_pdf_mode:
            agent_label = f"{active_agent} • PDF RAG"
        else:
            agent_label = active_agent

        st.caption(f"Agent: {agent_label}")
        st.markdown(response)

    # SAVE ASSISTANT RESPONSE

    save_message(
        user_id=user_id,
        role="assistant",
        content=response,
        agent=agent_label
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "agent": agent_label
    })

    st.session_state.question_count += 1

    st.rerun()


# ==========================================
# 12. FOOTER
# ==========================================

st.divider()

st.markdown(
    "<p style='text-align:center;color:gray;'>"
    "TEJTU AI • Intelligent Multi-Agent Assistant"
    "</p>",
    unsafe_allow_html=True
)
