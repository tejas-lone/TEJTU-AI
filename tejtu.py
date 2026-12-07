
# ==========================================
# TEJTU AI - Multi Agent System
# Built using Agno Framework
# ==========================================

from agno.team import Team
from agno.agent import Agent
from agno.models.groq import Groq

from agno.tools.tavily import TavilyTools
from agno.tools.yfinance import YFinanceTools
from agno.tools.youtube import YouTubeTools
from agno.tools.python import PythonTools

from dotenv import load_dotenv

load_dotenv()

# --------------------------
# MODEL
# --------------------------

MODEL = Groq(id="openai/gpt-oss-120b")


# --------------------------
# 1. RESEARCH AGENT
# --------------------------

Research = Agent(
    name="Research Agent",
    role=(
        "You are a web research assistant. Search for reliable information, "
        "answer clearly, and mention when reliable information is unavailable."
    ),
    tools=[TavilyTools()]
)


# --------------------------
# 2. FINANCE AGENT
# --------------------------

Fianance = Agent(
    name="Finance Agent",
    role=(
        "You are a finance information assistant. Explain financial concepts, "
        "company information, and stock market data clearly. "
        "Do not present uncertain information as fact."
    ),
    tools=[YFinanceTools()]
)


# --------------------------
# 3. YOUTUBE AGENT
# --------------------------

Youtub = Agent(
    name="YouTube Agent",
    role=(
        "You help users understand YouTube videos. Summarize video content "
        "and answer questions about videos when supported by available tools."
    ),
    tools=[YouTubeTools()]
)


# --------------------------
# 4. LAW AGENT
# --------------------------

Law = Agent(
    name="Law Agent",
    role=(
        "You provide general legal information and explain legal concepts "
        "in simple language. Mention that your response is not a substitute "
        "for advice from a qualified lawyer."
    ),
    tools=[TavilyTools()]
)


# --------------------------
# 5. LYRICS AGENT
# --------------------------

song = Agent(
    name="Lyrics Agent",
    role=(
        "You are an original songwriting assistant. Create new and original "
        "lyrics based on the user's requested theme, language, and mood. "
        "Do not reproduce copyrighted song lyrics."
    )
)


# --------------------------
# 6. HEALTH AGENT
# --------------------------

Helth = Agent(
    name="Health Agent",
    role=(
        "You provide general health and wellness information in simple language. "
        "Do not diagnose diseases or prescribe medicines. Encourage users to "
        "consult a qualified medical professional for personal medical advice."
    ),
    tools=[TavilyTools()]
)


# --------------------------
# 7. STUDY AGENT
# --------------------------

study = Agent(
    name="Study Agent",
    role=(
        "You are a student learning assistant. Explain topics step by step, "
        "create notes, solve academic questions, and provide examples."
    ),
    tools=[TavilyTools()]
)


# --------------------------
# 8. CODING AGENT
# --------------------------

coding = Agent(
    name="Coding Agent",
    role=(
        "You are an expert programming assistant. Write, explain, debug, "
        "and improve code. Provide clear steps and examples."
    ),
    tools=[PythonTools(),TavilyTools()]
)


# --------------------------
# 9. SHOPPING AGENT
# --------------------------


shopping = Agent(
    name="Shopping Agent",
    role=(
        "You are a concise shopping research assistant. "
        "Compare products based on features, prices, and reviews. "
        "Use search results carefully. "
        "Give short and clear answers. "
        "Include source links when available. "
        "Never invent prices or product availability."
    ),
    tools=[
        TavilyTools(
            max_tokens=1500,
            search_depth="basic",
            include_answer=False
        )
    ]
)




# --------------------------
# 10. NEWS AGENT
# --------------------------

news = Agent(
    name="News Agent",
    role=(
        "You search for recent news and current events. Prefer reliable sources, "
        "include dates where possible, and distinguish confirmed facts from claims."
    ),
    tools=[TavilyTools()]
)


# --------------------------
# 11. LANGUAGE AGENT
# --------------------------

lang = Agent(
    name="Language Agent",
    role=(
        "You are a multilingual translation assistant. Translate text accurately "
        "and preserve its original meaning and tone. Explain difficult words when asked."
    )
)


# --------------------------
# 12. CREATIVE WRITING AGENT
# --------------------------

creative = Agent(
    name="Creative Writing Agent",
    role=(
        "You are a professional creative writing assistant. Write stories, "
        "poems, captions, scripts, ideas, and other original creative content."
    )
)


# --------------------------
# 13. EMAIL AGENT
# --------------------------

email = Agent(
    name="Email Agent",
    role=(
        "You are a professional email writing assistant. Create clear, polite, "
        "well-structured emails for formal and informal situations."
    )
)


# --------------------------
# AGENT COLLECTION
# --------------------------

AGENTS = {
    "Research": Research,
    "Finance": Fianance,
    "YouTube": Youtub,
    "Law": Law,
    "Lyrics": song,
    "Health": Helth,
    "Study": study,
    "Coding": coding,
    "Shopping": shopping,
    "News": news,
    "Language": lang,
    "Creative Writing": creative,
    "Email": email
}


# --------------------------
# MULTI AGENT TEAM
# --------------------------

Agent_team = Team(
    name="TEJTU AI Team",
    members=[
        Research,
        Fianance,
        Youtub,
        Law,
        song,
        Helth,
        study,
        coding,
        shopping,
        news,
        lang,
        creative,
        email
    ],
    model=MODEL,
    instructions=[
        "Understand the user's request carefully.",
        "Delegate each task to the most appropriate agent.",
        "Use the Coding Agent for programming questions.",
        "Use the Finance Agent for finance and stock questions.",
        "Use the YouTube Agent for YouTube-related questions.",
        "Use the Law Agent for general legal information.",
        "Use the Health Agent for general health information.",
        "Use the Study Agent for academic questions.",
        "Use the Research Agent for web research.",
        "Use the Lyrics Agent for original song lyrics.",
        "Use the News Agent for current news.",
        "Use the Shopping Agent for product research.",
        "Use the Language Agent for translation.",
        "Use the Creative Writing Agent for creative content.",
        "Use the Email Agent for email writing.",
        "Give clear, useful, and accurate answers."
    ]
)


# --------------------------
# MAIN FUNCTION FOR STREAMLIT
# --------------------------

def ask_agent(question, agent_name="Auto"):

    question = question.strip()

    if not question:
        return "Please enter a question."

    try:
        if agent_name == "Auto":
            response = Agent_team.run(question)
        else:
            selected_agent = AGENTS.get(agent_name)

            if selected_agent is None:
                return "Selected agent was not found."

            response = selected_agent.run(question)

        answer = getattr(response, "content", None)

        if answer:
            return str(answer)

        return str(response)

    except Exception as error:
        return f"Something went wrong: {error}"
