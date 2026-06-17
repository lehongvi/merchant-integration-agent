---
name: merchant-integration-agent
description: AI agent that answers questions about merchant integration, API setup, payment processing, and onboarding processes. Uses knowledge base for common FAQs.
---

# Merchant Integration Agent

This skill enables an AI assistant to answer common questions about merchant integration, including API setup, payment processing, onboarding, and technical documentation.

## Capabilities

- Answer FAQs about merchant integration
- Provide API documentation and setup guides
  - Explain payment processing workflows
- Guide through merchant onboarding steps
- Troubleshoot common integration issues

## Usage

Simply ask questions about merchant integration in natural language:

- "How do I integrate the payment API?"
- "What are the requirements for merchant onboarding?"
- "Explain the webhook setup process"
- "How to handle payment callbacks?"
- "What authentication methods are supported?"

## Knowledge Base

The agent uses a structured knowledge base stored in the `knowledge/` directory:

- `faqs.json` - Common questions and answers
- `api-docs.md` - API documentation reference
- `onboarding-guide.md` - Step-by-step onboarding process

## Response Format

When answering questions, provide:
1. Clear, concise answer
2. Code examples when relevant
3. Links to documentation
4. Next steps if applicable
