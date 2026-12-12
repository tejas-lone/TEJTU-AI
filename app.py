
# ============================================================
# TEJTU AI - CHATGPT STYLE MULTI-AGENT ASSISTANT
# ============================================================

import os
import streamlit as st
from dotenv import load_dotenv


# ============================================================
# 1. CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="TEJTU AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()

try:
    api_key = st.secrets.get("GROQ_API_KEY", "")
except Exception:
    api_key = ""

if api_key:
    os.environ["GROQ_API_KEY"] = api_key


# TAVILY API KEY

try:
    tavily_key = st.secrets.get("TAVILY_API_KEY", "")
except Exception:
    tavily_key = os.getenv("TAVILY_API_KEY", "")

if tavily_key:
    os.environ["TAVILY_API_KEY"] = tavily_key


if not os.environ.get("GROQ_API_KEY"):
    st.error(
        "GROQ_API_KEY not found. "
        "Check your .env or Streamlit Secrets."
    )
    st.stop()


# ============================================================
# 2. BACKEND IMPORTS
# ============================================================

from tejtu import ask_agent, AGENTS

from database import (
    create_table,
    save_message,
    get_messages,
    clear_messages
)

from auth import (
    register_user,
    login_user
)

from rag import (
    upload_pdf,
    get_pdf_context,
    get_user_documents,
    delete_pdf
)

create_table()


# ============================================================
# 3. SESSION STATE
# ============================================================

defaults = {
    "current_user": None,
    "messages": [],
    "question_count": 0,
    "show_login": False,
    "selected_agent": "Auto",
    "pdf_mode": False,
    "history_mode": False,
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 4. USER FUNCTIONS
# ============================================================

def logged_in():

    return st.session_state.current_user is not None


def get_user_id():

    if logged_in():
        return st.session_state.current_user["id"]

    return None


def get_username():

    if logged_in():
        return st.session_state.current_user["username"]

    return "Guest"


# ============================================================
# 5. CHAT FUNCTIONS
# ============================================================

def start_new_chat():

    st.session_state.messages = []

    st.session_state.history_mode = False

    st.session_state.pdf_mode = False


def load_chat_history():

    if not logged_in():
        return

    try:

        data = get_messages(get_user_id())

        st.session_state.messages = data or []

        st.session_state.history_mode = True

    except Exception as error:

        st.error(f"Could not load chat history: {error}")


def save_chat(role, content):

    if not logged_in():
        return

    try:

        save_message(
            get_user_id(),
            role,
            content,
            st.session_state.selected_agent
        )

    except Exception as error:

        st.warning(
            f"Message could not be saved: {error}"
        )


# ============================================================
# 6. AI RESPONSE FUNCTION - CONVERSATION MEMORY
# ============================================================

def process_question(question):

    question = question.strip()

    if not question:
        return

    # GUEST QUESTION LIMIT

    if (
        not logged_in()
        and st.session_state.question_count >= 5
    ):

        st.session_state.show_login = True

        return

    if not logged_in():

        st.session_state.question_count += 1


    # GET PREVIOUS CONVERSATION
    # Current question is not included in history.

    conversation_history = (
        st.session_state.messages[-8:].copy()
    )


    # SAVE CURRENT USER MESSAGE

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    save_chat("user", question)


    final_question = question


    # ========================================================
    # PDF KNOWLEDGE
    # ========================================================

    if st.session_state.pdf_mode:

        if not logged_in():

            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    "Please login to use your uploaded "
                    "PDF documents."
                )
            })

            return

        try:

            context = get_pdf_context(
                question,
                get_user_id()
            )

            if context:

                final_question = (
                    "Use the following uploaded PDF context "
                    "to answer the user's question.\n\n"
                    f"{context}\n\n"
                    f"User Question: {question}"
                )

        except Exception as error:

            st.warning(
                f"PDF search error: {error}"
            )


    # ========================================================
    # SELECTED AGENT
    # ========================================================

    selected_agent = st.session_state.selected_agent


    # ========================================================
    # GET AI RESPONSE
    # ========================================================

    try:

        with st.spinner("✦ TEJTU is thinking..."):

            response = ask_agent(
                final_question,
                selected_agent,
                conversation_history=conversation_history
            )

            response = str(response)

    except Exception as error:

        response = (
            f"Something went wrong: {error}"
        )


    # ========================================================
    # SAVE ASSISTANT RESPONSE
    # ========================================================

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    save_chat("assistant", response)


# ============================================================
# 7. CSS - BLACK + BLUE CHATGPT STYLE
# ============================================================

st.markdown("""
<style>

/* MAIN APP */

.stApp {
    background: #101827;
    color: #E8EDF7;
}


/* MAIN CONTENT */

.block-container {
    max-width: 1000px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}


/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #080E19;
    border-right: 1px solid #1A2940;
}

section[data-testid="stSidebar"] * {
    color: #DCE6F5;
}


/* SIDEBAR BUTTONS */

section[data-testid="stSidebar"] .stButton button {
    background: transparent;
    color: #DCE6F5;
    border: none;
    border-radius: 9px;
    text-align: left;
    padding: 10px 12px;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background: #17243A;
    color: #FFFFFF;
}


/* HEADINGS */

h1, h2, h3 {
    color: #F5F8FF !important;
}


/* TEXT */

p, label {
    color: #C5D2E7;
}


/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: transparent;
    border: none;
    padding: 14px 5px;
}


/* CHAT INPUT */

[data-testid="stChatInput"] {
    background: #17243A !important;
    border: 1px solid #29466F !important;
    border-radius: 18px !important;
}

[data-testid="stChatInput"] textarea {
    color: #FFFFFF !important;
}


/* INPUT FIELDS */

.stTextInput input,
.stTextArea textarea {
    background: #17243A !important;
    color: #FFFFFF !important;
    border: 1px solid #29466F !important;
    border-radius: 9px !important;
}


/* BUTTONS */

.stButton button[kind="primary"],
.stFormSubmitButton button {
    background: #1769FF !important;
    color: white !important;
    border: none !important;
    border-radius: 9px !important;
}


/* SELECT BOX */

.stSelectbox div[data-baseweb="select"] {
    background: #17243A;
}


/* EXPANDERS */

[data-testid="stExpander"] {
    background: transparent;
    border: none;
}


/* FILE UPLOADER */

[data-testid="stFileUploader"] {
    background: transparent;
}


/* DIVIDERS */

hr {
    border-color: #1A2940 !important;
}


/* HIDE STREAMLIT FOOTER */

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}


/* HOME SCREEN ALIGNMENT */

.home-screen {
    text-align: center;
    padding-top: 130px;
    padding-bottom: 35px;
}


/* MOBILE */

@media(max-width: 768px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .home-screen {
        padding-top: 100px;
    }

}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 8. SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("""
    <h2 style="color:#FFFFFF; margin-bottom:0;">
        ✦ TEJTU <span style="color:#3985FF;">AI</span>
    </h2>

    <p style="
        color:#7185A5;
        font-size:12px;
        margin-top:3px;
    ">
        SMARTER TOGETHER
    </p>
    """, unsafe_allow_html=True)


    st.divider()


    # NEW CHAT

    if st.button(
        "＋  New Chat",
        use_container_width=True
    ):

        start_new_chat()

        st.rerun()


    # CHAT HISTORY

    if logged_in():

        if st.button(
            "◷  Chat History",
            use_container_width=True
        ):

            load_chat_history()

            st.rerun()


    st.markdown("### Your Workspace")


    # ========================================================
    # AGENT SELECTION
    # ========================================================

    with st.expander(
        "✦  AI Agents",
        expanded=False
    ):

        agent_options = [
            "Auto"
        ] + list(AGENTS.keys())

        selected_agent = st.selectbox(
            "Choose your AI Agent",
            agent_options,
            index=(
                agent_options.index(
                    st.session_state.selected_agent
                )
                if st.session_state.selected_agent in agent_options
                else 0
            ),
            key="agent_selector"
        )

        st.session_state.selected_agent = selected_agent

        st.caption(
            "Auto mode automatically selects "
            "the appropriate agent."
        )


    # ========================================================
    # PDF ASSISTANT
    # ========================================================

    with st.expander(
        "▤  PDF Assistant",
        expanded=False
    ):

        if logged_in():

            st.toggle(
                "Use PDF knowledge",
                key="pdf_mode"
            )

            uploaded_pdf = st.file_uploader(
                "Upload your PDF",
                type=["pdf"],
                key="pdf_upload"
            )

            if uploaded_pdf is not None:

                if st.button(
                    "Upload PDF",
                    use_container_width=True
                ):

                    with st.spinner("Uploading PDF..."):

                        success, message = upload_pdf(
                            uploaded_pdf,
                            get_user_id()
                        )

                    if success:

                        st.success(message)

                    else:

                        st.error(message)


            # SHOW UPLOADED DOCUMENTS

            try:

                documents = get_user_documents(
                    get_user_id()
                )

                if documents:

                    st.markdown("**Your Documents**")

                    selected_document = st.selectbox(
                        "Select document",
                        documents,
                        key="document_selector"
                    )

                    if st.button(
                        "Delete Selected PDF",
                        use_container_width=True
                    ):

                        success, message = delete_pdf(
                            selected_document,
                            get_user_id()
                        )

                        if success:

                            st.success(message)

                            st.rerun()

                        else:

                            st.error(message)

            except Exception as error:

                st.error(
                    f"Document error: {error}"
                )

        else:

            st.info(
                "Login to use PDF Assistant."
            )


    st.divider()


    # ========================================================
    # ACCOUNT
    # ========================================================

    if logged_in():

        st.markdown("**Account**")

        st.caption(get_username())


        # CLEAR CHAT HISTORY

        if st.button(
            "Clear Chat History",
            use_container_width=True
        ):

            try:

                clear_messages(get_user_id())

                st.session_state.messages = []

                st.session_state.history_mode = False

                st.success(
                    "Chat history cleared."
                )

                st.rerun()

            except Exception as error:

                st.error(str(error))


        # LOGOUT

        if st.button(
            "Logout",
            use_container_width=True
        ):

            st.session_state.current_user = None

            st.session_state.messages = []

            st.session_state.question_count = 0

            st.session_state.pdf_mode = False

            st.session_state.history_mode = False

            st.rerun()

    else:

        st.markdown("**Guest Account**")

        st.caption(
            f"Free questions: "
            f"{st.session_state.question_count}/5"
        )

        if st.button(
            "Login / Register",
            use_container_width=True
        ):

            st.session_state.show_login = True

            st.rerun()


# ============================================================
# 9. LOGIN / REGISTER DIALOG
# ============================================================

@st.dialog("Welcome to TEJTU AI")
def login_dialog():

    tab1, tab2 = st.tabs([
        "Login",
        "Register"
    ])


    # ========================================================
    # LOGIN
    # ========================================================

    with tab1:

        username = st.text_input(
            "Username",
            key="login_username"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button(
            "Login",
            type="primary",
            use_container_width=True
        ):

            result = login_user(
                username,
                password
            )

            if result:

                st.session_state.current_user = result

                st.session_state.messages = get_messages(
                    result["id"]
                )

                st.session_state.history_mode = True

                st.session_state.show_login = False

                st.success("Login successful!")

                st.rerun()

            else:

                st.error(
                    "Invalid username or password."
                )


    # ========================================================
    # REGISTER
    # ========================================================

    with tab2:

        username = st.text_input(
            "Create Username",
            key="register_username"
        )

        password = st.text_input(
            "Create Password",
            type="password",
            key="register_password"
        )

        if st.button(
            "Create Account",
            type="primary",
            use_container_width=True
        ):

            success, message = register_user(
                username,
                password
            )

            if success:

                st.success(message)

                st.info(
                    "Now login using your username and password."
                )

            else:

                st.error(message)


if st.session_state.show_login:

    login_dialog()


# ============================================================
# 10. MAIN CHAT SCREEN
# ============================================================

if not st.session_state.messages:

    st.markdown(
        "<div class='home-screen'>",
        unsafe_allow_html=True
    )

    st.markdown(
        "# :blue[TEJTU] AI"
    )

    st.markdown(
        "## How can I help you today?"
    )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )

else:

    for message in st.session_state.messages:

        role = message.get(
            "role",
            "assistant"
        )

        content = message.get(
            "content",
            ""
        )

        if role not in [
            "user",
            "assistant"
        ]:

            role = "assistant"

        with st.chat_message(role):

            st.markdown(content)


# ============================================================
# 11. CHAT INPUT
# ============================================================

prompt = st.chat_input(
    "Message TEJTU AI..."
)

if prompt:

    if (
        not logged_in()
        and st.session_state.question_count >= 5
    ):

        st.session_state.show_login = True

        st.rerun()

    else:

        process_question(prompt)

        st.rerun()
