# merchant-integration-agent

A GreenNode AgentBase agent (LangGraph) that answers merchant integration
questions — API setup, authentication, payment processing, webhooks, refunds,
onboarding, testing, SDKs, and troubleshooting — from a built-in knowledge base.

Provided comprehensive support to merchants throughout the entire integration lifecycle by addressing technical and business-related inquiries, clarifying integration requirements, and assisting in troubleshooting issues encountered during development and testing. Collaborated closely with merchants to ensure a clear understanding of API specifications, system configurations, transaction flows, error handling mechanisms, and certification procedures. Acted as a key point of contact between merchants and internal stakeholders, facilitating effective communication and coordinating with product, development, and operations teams to investigate and resolve integration challenges in a timely manner.

Monitored integration progress, identified potential risks or blockers, and proactively provided recommendations and best practices to help merchants achieve successful integration outcomes. Assisted merchants in validating transaction scenarios, executing test cases, and meeting go-live readiness requirements. Additionally, documented common integration issues, FAQs, and resolution guidelines to improve knowledge sharing and reduce onboarding time for future integrations. Through continuous support, timely issue resolution, and effective collaboration, contributed to delivering a smooth, efficient, and positive onboarding experience for merchants from initial setup through production deployment.


## How it works

At startup the agent loads `knowledge/` (`faqs.json`, `api-docs.md`,
`onboarding-guide.md`) and injects it into the system prompt. Each chat turn is
answered by the LLM grounded on that knowledge base.

## Prerequisites

- Python 3.10+
- A GreenNode IAM Service Account ([create one here](https://iam.console.vngcloud.vn/service-accounts))

## Setup

1. Create and activate a virtual environment:
   ```bash
   # macOS/Linux:
   python3 -m venv venv && source venv/bin/activate

   # Windows (PowerShell):
   python -m venv venv; venv\Scripts\Activate.ps1
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure credentials for **local development**:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

   > **Note**: When deployed on AgentBase Runtime, the IAM service account and
   > Agent Identity are managed by the runtime — no manual credential config in
   > the container.

## Configure LLM

This project uses any OpenAI-compatible LLM provider. Set in `.env`:

```
LLM_API_KEY=your-api-key
LLM_BASE_URL=your-provider-base-url
LLM_MODEL=your-model-name
```

**Provider examples:**
- **GreenNode AIP**: use `/agentbase-llm` to get an API key. Set `LLM_BASE_URL=https://maas-llm-aiplatform-hcm.api.vngcloud.vn/v1`
- **OpenAI**: set `LLM_BASE_URL=https://api.openai.com/v1`, model e.g. `gpt-4o`
- **Ollama** (local): set `LLM_BASE_URL=http://localhost:11434/v1` (no key needed)

## Run Locally

```bash
python3 main.py
```

The agent starts on `http://0.0.0.0:8080`.

> **Note**: The chat UI served at `GET /` loads `marked`, `DOMPurify`, and
> `highlight.js` from a CDN (jsDelivr), so the browser needs internet access.
> For fully offline use, vendor those libraries locally and update the `<script>`
> and `<link>` tags in `static/index.html`.

Test it:
```bash
curl -X POST http://127.0.0.1:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I set up webhooks?"}'
```

Health check:
```bash
curl http://127.0.0.1:8080/health
```

## Deploy to AgentBase Runtime

Use `/agentbase-deploy` to build the image, push it to the Container Registry,
and create/update the runtime.

## Project Structure

- `main.py` - LangGraph agent entrypoint, loads knowledge base into the prompt
- `knowledge/` - merchant integration knowledge base (FAQs + docs)
- `Dockerfile` - container image definition
- `requirements.txt` - Python dependencies
- `.greennode.json` - AgentBase configuration
- `.env.example` - environment variable template
