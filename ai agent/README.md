# TechSolve Operations Assistant

The TechSolve Operations Assistant is a natural-language analytics agent
developed with Chainlit, Gemini function calling and Pandas.

## Capabilities

- Answers operational questions about support-ticket data
- Selects approved Python analytics tools using Gemini function calling
- Calculates figures from the dataset rather than asking the language model
  to estimate them
- Supports team, SLA, escalation, CSAT, category, regional, channel,
  priority, holiday and time-trend analysis
- Provides concise, data-grounded insights

## Local setup

Install dependencies:

```bash
pip install -r requirements.txt

## Live AI Analytics Assistant
The deployed application is available at:

https://techsolve-ai-analytics.onrender.com/