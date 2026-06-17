# Chat UI for merchant-integration-agent — Design

**Date:** 2026-06-17
**Status:** Approved (pending spec review)

## Goal

Add a browser-based chat UI for the existing `merchant-integration-agent`, a
GreenNode AgentBase / LangGraph backend that answers merchant integration
questions (API setup, authentication, webhooks, refunds, onboarding, testing,
SDKs, troubleshooting) grounded on a local knowledge base. Today the agent only
exposes an HTTP API (`POST /invocations`, `GET /health`) and has no UI.

## Knowledge base (what the UI is built around)

The agent answers from `app/knowledge/`:

- `faqs.json` — 10 FAQs, each with `id`, `question`, `answer`, `category`,
  `tags`, plus a `categories` array mapping category id → display name.
- `api-docs.md` — API reference (base URLs, endpoints, error codes, rate limits).
- `onboarding-guide.md` — 8-step onboarding walkthrough.

The 8 categories are: API Setup, Authentication, Integrations, Onboarding,
Payments, Testing, Troubleshooting, Billing & Pricing. The UI's welcome screen
mirrors this taxonomy (served from the backend, see below) so it never drifts
from the knowledge base. Branding: **"Merchant Integration Assistant"** (matches
the system prompt).

## Architecture

A single self-contained `app/static/index.html` (HTML + CSS + vanilla JS, no
build step) served by the existing Python/Starlette app at `GET /`. The page
calls `POST /invocations` for chat and `GET /faqs` for the welcome screen, both
on the same origin — no CORS, one process, one deploy.

```
Browser (index.html)  ──GET /──────▶  main.py serves HTML
        │             ──GET /faqs───▶  categories + questions (from faqs.json)
        │
        └──POST /invocations {messages:[…]}──▶  LangGraph chatbot ──▶ {response}
```

`GreenNodeAgentBaseApp` extends Starlette, so `GET /` and `GET /faqs` routes can
be registered in `main.py` after app construction via `app.add_route(...)`.

## Backend changes (`main.py`)

Minimal and backward-compatible.

1. **Serve the page.** Load `static/index.html` once at startup into a string.
   Register `app.add_route("/", index, methods=["GET"])` where `index` returns
   a `starlette.responses.HTMLResponse` with that content.

2. **Serve the FAQ taxonomy.** Add a `load_faqs()` helper that parses
   `knowledge/faqs.json` and returns a compact payload for the welcome screen:
   the `categories` array plus a list of `{id, question, category}` (answers and
   tags omitted — only questions are needed for the chips). Register
   `app.add_route("/faqs", faqs, methods=["GET"])` returning it as JSON. Always
   in sync with the knowledge base since it reads the same file.

3. **Accept conversation history.** The `handler` reads
   `payload["messages"]` — a list of `{"role": "user"|"assistant", "content":
   "..."}`. It maps these to LangChain tuples and feeds the full list into
   `graph.invoke({"messages": [...]})`. If `messages` is absent it falls back to
   the existing single `payload["message"]` field (backward-compatible). The
   system prompt continues to be prepended inside the `chatbot` node, so the
   graph definition does not change.

4. **Response shape unchanged:** `{status, response, timestamp, session_id}`.
   The UI reads `response`.

LangChain note: tuple roles `"user"` and `"assistant"` are accepted by
`convert_to_messages` and map to Human/AI messages respectively.

## Frontend (`app/static/index.html`)

- **Header:** "Merchant Integration Assistant" title/subtitle + "New
  conversation" button.
- **Welcome screen** (shown when the chat is empty): a short greeting, then the
  FAQ taxonomy fetched from `GET /faqs` rendered as the 8 **categories**, each
  with its sample questions as clickable chips. Clicking any question sends it
  and transitions into the conversation view. If `GET /faqs` fails, fall back to
  a small built-in set of questions so the screen is never empty.
- **Conversation view:** a scrollable message list (user bubbles right-aligned,
  assistant left-aligned); an input box with a send button. Clean, responsive,
  light theme.
- **State:** an in-memory JS array of `{role, content}`. Each send appends the
  user turn, POSTs the whole array as `{messages: [...]}`, then appends the
  assistant reply from `response`.
- **Flow (all-at-once, no streaming):** on send, show a typing indicator while
  awaiting the single JSON response, then render the reply.
- **Features:**
  - **Markdown + code rendering** via CDN libraries: `marked` (markdown → HTML),
    `DOMPurify` (sanitize the rendered HTML — required because content is LLM
    output; prevents XSS), and `highlight.js` (syntax highlighting for code
    blocks). The knowledge base returns JavaScript, JSON, HTTP, and bash
    snippets, so highlighting covers those.
  - **Copy code button:** a small "Copy" button injected onto each rendered
    `<pre><code>` block.
  - **Clear / new conversation:** header button that empties the message array
    and returns to the welcome screen.
- **Error handling:** a non-200 response or network failure renders an inline
  error bubble ("Couldn't reach the assistant — try again") and leaves the
  conversation intact so the user can retry.

## Dependencies

- **Python:** no new packages.
- **Frontend:** three CDN scripts — `marked`, `DOMPurify`, `highlight.js`.
  This requires browser internet access, acceptable since the UI is loaded over
  the web. Fully offline/air-gapped rendering (vendoring the libs locally) is
  out of scope.
- **Packaging:** the Dockerfile already does `COPY . .`, so the new `static/`
  folder ships with no Dockerfile change.

## Testing

- **Manual:** run `python3 main.py`, open `http://127.0.0.1:8080/`. Verify:
  welcome screen shows the 8 categories with question chips; clicking a chip
  sends it; multi-turn follow-up retains context (e.g. ask a question, then
  "and how do I test that?"); markdown and code blocks render; copy button
  works; clear button returns to the welcome screen; and an error case (stop the
  LLM or use a bad key) shows the error bubble.
- **Backend:** `curl http://127.0.0.1:8080/faqs` returns categories + questions;
  `curl -X POST /invocations` with a `messages` array returns a grounded reply;
  the legacy single `message` field still works.

## Out of scope (YAGNI)

Token-by-token streaming, server-side session storage, auth/login, persistence
across page reloads, multi-language UI toggle.
