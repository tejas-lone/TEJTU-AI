
# ==========================================
# TEJTU AI - SMART MULTI AGENT SYSTEM
# ==========================================

from agno.agent import Agent
from agno.team import Team
from agno.models.groq import Groq

from agno.tools.tavily import TavilyTools
from agno.tools.yfinance import YFinanceTools
from agno.tools.youtube import YouTubeTools
from agno.tools.python import PythonTools

from dotenv import load_dotenv

load_dotenv()


# ==========================================
# 1. MODEL CONFIGURATION
# ==========================================

MODEL = Groq(id="openai/gpt-oss-120b")


# ==========================================
# 2. TAVILY SEARCH CONFIGURATION
# ==========================================

def search_tool():
    return TavilyTools(
        max_tokens=1200,
        search_depth="basic",
        include_answer=False
    )


# ==========================================
# 3. AI AGENTS
# ==========================================

Research = Agent(
    name="Research Agent",
    role="Search reliable sources and provide accurate, concise answers.",
    model=MODEL,
    tools=[search_tool()]
)

Fianance = Agent(
    name="Finance Agent",
    role="Explain financial concepts, company information and stock data. Never invent financial figures.",
    model=MODEL,
    tools=[YFinanceTools()]
)

Youtub = Agent(
    name="YouTube Agent",
    role="Summarize available YouTube video content and answer questions. Never invent video information.",
    model=MODEL,
    tools=[YouTubeTools()]
)

Law = Agent(
    name="Law Agent",
    role="Provide general legal information in simple language. Clarify that answers are not a substitute for qualified legal advice.",
    model=MODEL,
    tools=[search_tool()]
)

song = Agent(
    name="Lyrics Agent",
    role="Create original song lyrics based on the requested theme, language and mood. Never reproduce copyrighted song lyrics.",
    model=MODEL
)

Helth = Agent(
    name="Health Agent",
    role="Provide general health information. Never diagnose diseases or prescribe medicines. Encourage professional medical advice when appropriate.",
    model=MODEL,
    tools=[search_tool()]
)

study = Agent(
    name="Study Agent",
    role="Explain academic concepts step by step using simple language. Create notes, solve questions and provide examples.",
    model=MODEL,
    tools=[search_tool()]
)

coding = Agent(
    name="Coding Agent",
    role="Write, explain, debug and improve code. Provide complete working solutions when requested and explain them step by step.",
    model=MODEL,
    tools=[
        PythonTools(),
        search_tool()
    ]
)

shopping = Agent(
    name="Shopping Agent",
    role="Compare products using features, prices and reviews. Include source links when available. Never invent prices or availability.",
    model=MODEL,
    tools=[
        TavilyTools(
            max_tokens=1500,
            search_depth="basic",
            include_answer=False
        )
    ]
)

news = Agent(
    name="News Agent",
    role="Search recent news. Prefer reliable sources, include dates where possible and separate confirmed facts from unverified claims.",
    model=MODEL,
    tools=[search_tool()]
)

lang = Agent(
    name="Language Agent",
    role="Translate accurately while preserving meaning and tone. Explain difficult words when requested.",
    model=MODEL
)

creative = Agent(
    name="Creative Writing Agent",
    role="Write original stories, poems, captions, scripts and creative ideas.",
    model=MODEL
)

email = Agent(
    name="Email Agent",
    role="Create clear, polite and professional emails.",
    model=MODEL
)


# ==========================================
# 4. AGENT COLLECTION
# ==========================================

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


# ==========================================
# 5. HINDI + HINGLISH SMART ROUTER
# ==========================================

def detect_agent(question):

    q = question.lower().strip()

    if any(word in q for word in [
        "youtube.com", "youtu.be",
        "youtube video", "video summary",
        "summarize video", "video summarize",
        "video transcript", "video ka summary",
        "video samjhao", "youtube link"
    ]):
        return "YouTube"

    if any(word in q for word in [
        "python", "programming", "coding", "code",
        "debug", "error in code", "bug",
        "javascript", "html", "css", "streamlit",
        "api integration", "sql", "database",
        "function", "class in python",
        "program banao", "code likho",
        "coding sikhao", "calculator banao",
        "website banao", "app banao",
        "software banao", "program likho",
        "code samjhao", "error solve karo",
        "coding kaise", "website create"
    ]):
        return "Coding"

    if any(word in q for word in [
        "stock", "share market", "stock market",
        "finance", "financial", "investment",
        "investing", "trading", "nifty", "sensex",
        "crypto price", "bitcoin price",
        "company revenue", "dividend", "portfolio",
        "share bazaar", "stock market kya",
        "paise invest", "investment kaise",
        "mutual fund", "share price",
        "market analysis", "stock price",
        "share kharid", "stock analysis"
    ]):
        return "Finance"

    if any(word in q for word in [
        "law", "legal", "court", "constitution",
        "article of constitution", "ipc", "bns",
        "fir", "bail", "rights", "advocate",
        "lawyer", "judiciary", "kanoon",
        "kanuni salah", "legal rights",
        "case file", "police complaint",
        "court case", "vakil", "adhikar"
    ]):
        return "Law"

    if any(word in q for word in [
        "health", "medical", "symptom", "disease",
        "doctor", "medicine", "nutrition", "diet",
        "fitness", "wellness", "blood pressure",
        "diabetes", "fever", "headache",
        "bukhar", "sir dard", "sehat",
        "weight loss", "exercise", "bimari",
        "tabiyat", "health problem", "wajan"
    ]):
        return "Health"

    if any(word in q for word in [
        "buy", "buying", "purchase", "shopping",
        "product comparison", "compare phones",
        "best laptop", "best phone", "price of phone",
        "price comparison", "review of product",
        "which phone", "which laptop",
        "kharidna", "kharidne", "kaunsa phone",
        "best mobile", "laptop suggest",
        "product compare", "phone ki price",
        "mobile ki price", "best product",
        "phone recommend", "laptop recommend"
    ]):
        return "Shopping"

    if any(word in q for word in [
        "latest news", "breaking news", "today news",
        "current news", "headlines", "news today",
        "recent news", "election results",
        "aaj ki khabar", "taaza khabar",
        "latest update", "aaj ki news",
        "desh ki khabar", "duniya ki khabar",
        "samachar", "news batao"
    ]):
        return "News"

    if any(word in q for word in [
        "song lyrics", "write a song", "songwriting",
        "romantic song", "sad song", "rap lyrics",
        "hindi song lyrics", "write lyrics",
        "gaana likho", "song banao",
        "romantic gana", "sad gana",
        "rap likho", "lyrics likho",
        "naya gana", "song create"
    ]):
        return "Lyrics"

    if any(word in q for word in [
        "translate", "translation", "meaning in hindi",
        "meaning in english", "convert into hindi",
        "convert into english", "translate into",
        "grammar correction", "hindi meaning",
        "english meaning", "iska matlab",
        "hindi mein translate", "english mein translate",
        "anuvad karo", "sentence correct karo",
        "iska meaning", "english mein batao"
    ]):
        return "Language"

    if any(word in q for word in [
        "write an email", "draft an email",
        "professional email", "email format",
        "leave application", "job application email",
        "resignation email", "reply to email",
        "email likho", "mail likho",
        "chutti ki application", "leave letter",
        "professional mail", "email draft"
    ]):
        return "Email"

    if any(word in q for word in [
        "write a story", "short story", "poem",
        "write a poem", "caption", "script",
        "creative writing", "motivational story",
        "dialogue writing", "kahani likho",
        "kavita likho", "shayari likho",
        "dialogue likho", "story banao",
        "motivational kahani", "poetry",
        "romantic shayari"
    ]):
        return "Creative Writing"

    if any(word in q for word in [
        "study", "exam", "homework", "assignment",
        "explain chapter", "solve equation",
        "mathematics", "maths", "science",
        "history", "geography", "notes",
        "definition", "syllabus", "student",
        "padhai", "parhai", "exam ki tayari",
        "notes chahiye", "question solve",
        "chapter samjhao", "formula batao",
        "sawal hal", "school work", "college work",
        "padhai karo", "exam preparation",
        "question paper", "answer likho"
    ]):
        return "Study"

    return "Research"


# ==========================================
# 6. MULTI AGENT TEAM
# ==========================================

Agent_team = Team(
    name="TEJTU AI Team",
    members=list(AGENTS.values()),
    model=MODEL,
    instructions=[
        "Understand the user's request carefully.",
        "Delegate only to relevant agents.",
        "Avoid unnecessary delegation.",
        "Use only tools needed for the task.",
        "Give accurate and clear answers."
    ]
)


# ==========================================
# 7. RESPONSE QUALITY GUIDELINES
# ==========================================

RESPONSE_GUIDELINES = """
Follow these response guidelines:

1. Give accurate and relevant answers.
2. Use headings and bullet points when useful.
3. Explain difficult topics step by step in simple language.
4. Keep simple answers short and direct.
5. For coding questions, provide complete working code when requested.
6. Explain important code sections clearly.
7. For study questions, include simple examples where useful.
8. Never invent facts, prices, sources or results.
9. Mention uncertainty when information is unavailable.
10. Respond in the language used by the user.
"""


# ==========================================
# 8. CONVERSATION MEMORY
# ==========================================

def build_conversation_context(conversation_history):

    if not conversation_history:
        return "No previous conversation."

    recent_messages = conversation_history[-8:]

    history_lines = []

    for message in recent_messages:

        role = message.get("role", "user")
        content = str(message.get("content", ""))

        if role in ["user", "assistant"] and content.strip():

            history_lines.append(
                f"{role.upper()}: {content}"
            )

    return "\n".join(history_lines) or "No previous conversation."


# ==========================================
# 9. MAIN FUNCTION FOR STREAMLIT
# ==========================================

def ask_agent(
    question,
    agent_name="Auto",
    conversation_history=None
):

    question = question.strip()

    if not question:
        return "Please enter a question."

    try:

        # AUTO MODE
        if agent_name == "Auto":

            selected_name = detect_agent(question)
            selected_agent = AGENTS[selected_name]

        # MANUAL MODE
        else:

            selected_agent = AGENTS.get(agent_name)

            if selected_agent is None:
                return "Selected agent was not found."

            selected_name = agent_name

        print(f"TEJTU ROUTER: Selected Agent = {selected_name}")

        # BUILD MEMORY CONTEXT
        history_text = build_conversation_context(
            conversation_history
        )

        # ENHANCED QUESTION
        enhanced_question = f"""
{RESPONSE_GUIDELINES}

PREVIOUS CONVERSATION:
{history_text}

CURRENT USER QUESTION:
{question}

Use previous conversation only when relevant.
Understand follow-up questions using the conversation context.
Do not repeat old answers unnecessarily.
If the user starts a new topic, answer the new topic directly.
"""

        response = selected_agent.run(enhanced_question)

        answer = getattr(response, "content", None)

        if answer:
            return str(answer)

        return str(response)

    except Exception as error:

        error_message = str(error)

        print(f"TEJTU AI ERROR: {error_message}")

        if (
            "rate_limit" in error_message.lower()
            or "tokens per day" in error_message.lower()
            or "tokens per minute" in error_message.lower()
        ):
            return (
                "TEJTU AI has temporarily reached its API usage limit. "
                "Please try again later."
            )

        return f"Something went wrong: {error_message}"
