# Chat UI for merchant-integration-agent — Design

**Date:** 2026-06-17
**Status:** Approved (pending spec review)

## Goal

Add a browser-based chat UI for the existing `merchant-integration-agent`, a
GreenNode AgentBase / LangGraph backend that answers merchant integration
questions (API setup, authentication, webhooks, refunds, onboarding, testing,
SDKs, troubleshooting) grounded on a local knowledge base. Today the agent only
exposes an HTTP API (`POST /invocations`, `GET /health`) and has no UI.

## Architecture

A single self-contained `app/static/index.html` (HTML + CSS + vanilla JS, no
build step) served by the existing Python/Starlette app at `GET /`. The page
calls the existing `POST /invocations` endpoint on the same origin — no CORS,
one process, one deploy.

```
Browser (index.html)  ──GET /──▶  main.py serves HTML
        │
        └──POST /invocations {messages:[…]}──▶  LangGraph chatbot ──▶ {response}
```

`GreenNodeAgentBaseApp` extends Starlette, so a `GET /` route can be registered
in `main.py` after app construction via `app.add_route(...)`.

## Backend changes (`main.py`)

Minimal and backward-compatible.

1. **Serve the page.** Load `static/index.html` once at startup into a string.
   Register `app.add_route("/", index, methods=["GET"])` where `index` returns
   a `starlette.responses.HTMLResponse` with that content.

2. **Accept conversation history.** The `handler` reads
   `payload["messages"]` — a list of `{"role": "user"|"assistant", "content":
   "..."}`. It maps these to LangChain tuples and feeds the full list into
   `graph.invoke({"messages": [...]})`. If `messages` is absent it falls back to
   the existing single `payload["message"]` field (backward-compatible). The
   system prompt continues to be prepended inside the `chatbot` node, so the
   graph definition does not change.

3. **Response shape unchanged:** `{status, response, timestamp, session_id}`.
   The UI reads `response`.

LangChain note: tuple roles `"user"` and `"assistant"` are accepted by
`convert_to_messages` and map to Human/AI messages respectively.

## Frontend (`app/static/index.html`)

- **Layout:** header with assistant name + "New conversation" button; a
  scrollable message list (user bubbles right-aligned, assistant left-aligned);
  an input box with a send button. Clean, responsive, light theme.
- **State:** an in-memory JS array of `{role, content}`. Each send appends the
  user turn, POSTs the whole array as `{messages: [...]}`, then appends the
  assistant reply from `response`.
- **Flow (all-at-once, no streaming):** on send, show a typing indicator while
  awaiting the single JSON response, then render the reply.
- **Features:**
  - **Markdown + code rendering** via CDN libraries: `marked` (markdown → HTML),
    `DOMPurify` (sanitize the rendered HTML — required because content is LLM
    output; prevents XSS), and `highlight.js` (syntax highlighting for code
    blocks).
  - **Suggested starter questions:** ~4 clickable chips shown when the chat is
    empty (e.g. "How do I set up webhooks?", "How does authentication work?",
    "How do I process a refund?", "How do I test my integration?"). Clicking a
    chip sends it.
  - **Copy code button:** a small "Copy" button injected onto each rendered
    `<pre><code>` block.
  - **Clear / new conversation:** header button that empties the message array
    and re-shows the starter chips.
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
  send/reply works; multi-turn follow-up retains context (e.g. ask a question,
  then "and how do I test that?"); markdown and code blocks render; copy button
  works; starter chips send; clear button resets; and an error case (stop the
  LLM or use a bad key) shows the error bubble.
- **Backend:** `curl -X POST /invocations` with a `messages` array returns a
  grounded reply; the legacy single `message` field still works.

## Out of scope (YAGNI)

Token-by-token streaming, server-side session storage, auth/login, persistence
across page reloads, multi-language UI toggle.
