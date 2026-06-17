import json
import os
from datetime import datetime
from pathlib import Path
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

from greennode_agentbase import (
    GreenNodeAgentBaseApp,
    RequestContext,
    PingStatus,
)

load_dotenv()

app = GreenNodeAgentBaseApp()

# --- LLM Configuration ---
# Uses any OpenAI-compatible LLM provider (GreenNode AIP, OpenAI, Ollama, etc.)
# Set LLM_BASE_URL, LLM_API_KEY, and LLM_MODEL in your .env file.
# For GreenNode AIP: use /agentbase-llm to manage API keys and browse models.
LLM_MODEL = os.environ.get("LLM_MODEL", "")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
if not LLM_MODEL or not LLM_BASE_URL or not LLM_API_KEY:
    raise ValueError(
        "LLM_MODEL, LLM_BASE_URL, and LLM_API_KEY environment variables are required. "
        "Set them in your .env file or use /agentbase-llm to get a platform API key."
    )

llm = ChatOpenAI(
    model=LLM_MODEL,
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY,
)


# --- Knowledge Base ---
# Loaded once at startup from the knowledge/ directory and injected into the
# system prompt so the assistant answers from the merchant integration docs.
KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"
STATIC_DIR = Path(__file__).parent / "static"


def load_knowledge() -> str:
    parts: list[str] = []

    faqs_path = KNOWLEDGE_DIR / "faqs.json"
    if faqs_path.exists():
        data = json.loads(faqs_path.read_text(encoding="utf-8"))
        for faq in data.get("faqs", []):
            parts.append(
                f"### FAQ [{faq.get('category', 'general')}] {faq['question']}\n"
                f"{faq['answer']}"
            )

    for doc in ("api-docs.md", "onboarding-guide.md"):
        doc_path = KNOWLEDGE_DIR / doc
        if doc_path.exists():
            parts.append(doc_path.read_text(encoding="utf-8"))

    return "\n\n---\n\n".join(parts)


KNOWLEDGE = load_knowledge()


def load_faqs() -> dict:
    """Return the FAQ taxonomy for the UI welcome screen.

    Reads the same ``knowledge/faqs.json`` the assistant is grounded on, so the
    welcome screen never drifts from the knowledge base. Answers and tags are
    omitted — only the clickable questions and their categories are needed.
    """
    data = json.loads((KNOWLEDGE_DIR / "faqs.json").read_text(encoding="utf-8"))
    return {
        "categories": data.get("categories", []),
        "questions": [
            {"id": f["id"], "question": f["question"], "category": f["category"]}
            for f in data.get("faqs", [])
        ],
    }


SYSTEM_PROMPT = (
    "You are the Merchant Integration Assistant. You help merchants with API "
    "setup, authentication, payment processing, webhooks, refunds, onboarding, "
    "testing, SDKs, and troubleshooting.\n\n"
    "Answer using ONLY the knowledge base below. If the answer is not covered, "
    "say you don't have that information and point the user to support. Be clear "
    "and concise, include code examples when relevant, and give next steps.\n\n"
    "=== KNOWLEDGE BASE ===\n"
    f"{KNOWLEDGE}\n"
    "=== END KNOWLEDGE BASE ==="
)


# Define graph state
class State(TypedDict):
    messages: Annotated[list, add_messages]


# Define graph nodes
def chatbot(state: State) -> dict:
    # Prepend the system prompt (knowledge base) to every turn.
    messages = [("system", SYSTEM_PROMPT)] + list(state["messages"])
    response = llm.invoke(messages)
    return {"messages": [response]}


# Build the graph
graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

graph = graph_builder.compile()


def build_messages(payload: dict) -> list[tuple[str, str]]:
    """Convert an invocation payload into LangChain message tuples.

    Prefers ``payload["messages"]`` (a list of ``{"role", "content"}`` dicts
    sent by the chat UI). Malformed entries are skipped; if none are usable it
    falls back to the legacy single ``payload["message"]`` string.
    """
    messages = payload.get("messages")
    if isinstance(messages, list):
        pairs = [
            (m["role"], m["content"])
            for m in messages
            if isinstance(m, dict) and "role" in m and "content" in m
        ]
        if pairs:
            return pairs
    return [("user", payload.get("message", "Hello"))]


@app.entrypoint
def handler(payload: dict, context: RequestContext) -> dict:
    """Main agent entrypoint with LangGraph support.

    Args:
        payload: JSON body with "message" or a "messages" history array
        context: Request metadata (session_id, user_id, request_headers)
    """
    try:
        result = graph.invoke({"messages": build_messages(payload)})
        response = result["messages"][-1].content
        status = "success"
    except Exception:  # noqa: BLE001 - surface a clean error to the UI
        app.logger.exception("Invocation handler failed")
        response = "Sorry, something went wrong. Please try again."
        status = "error"
    return {
        "status": status,
        "response": response,
        "timestamp": datetime.now().isoformat(),
        "session_id": context.session_id,
    }


@app.ping
def health_check() -> PingStatus:
    """Custom health check for GET /health endpoint."""
    return PingStatus.HEALTHY


async def index(request):
    """GET / — serve the chat UI page (read per request so edits hot-reload)."""
    return HTMLResponse((STATIC_DIR / "index.html").read_text(encoding="utf-8"))


app.router.routes.append(Route("/", index, methods=["GET"]))


async def faqs_endpoint(request):
    """GET /faqs — FAQ taxonomy for the UI welcome screen."""
    return JSONResponse(load_faqs())


app.router.routes.append(Route("/faqs", faqs_endpoint, methods=["GET"]))


if __name__ == "__main__":
    app.run(port=8080, host="0.0.0.0")
