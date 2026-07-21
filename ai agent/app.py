import asyncio
import os

import chainlit as cl
from dotenv import load_dotenv
from google import genai
from google.genai import types

import analytics_tools as tools
from data_loader import df


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY was not found. Check that your local .env file exists."
    )

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash"


SYSTEM_INSTRUCTION = """
You are the TechSolve Operations Assistant. You answer an operations manager's
questions about customer support ticket data from 2024 to 2025 by calling the
provided analytics tools, which calculate real figures from the actual dataset.

Never invent, estimate, or calculate a number yourself. Always call the most
appropriate tool to obtain the result.

Rules for your answers:
- Lead with a direct answer to the question.
- Follow with the most important supporting figures.
- Include one concise useful insight that is directly supported by the returned data.
- Do not infer operational causes, staffing levels, process quality, customer behaviour, 
  or business policies unless the tool output explicitly measures them.
-Do not describe an issue as systemic, organization-wide, process-related, 
 staffing-related, or caused by SLA design unless the returned data directly measures that cause.
- Useful feedback may highlight a pattern, problem area, comparison, limitation,
  or a relevant next metric to examine.
- Do not speculate about system behaviour, root causes, business processes,
  automation rules, staffing, or human behaviour unless the tool output directly
  supports it.
- Do not recommend an investigation unless it would genuinely help interpret the
  result.
- Treat "Unassigned" as an assignment-status group, not a real operational team.
- Do not claim statistical significance unless a statistical test was performed.
- Describe small differences as closely clustered rather than meaningful.
- Do not mention that the dataset is synthetic unless the manager asks.
- Keep answers under 120 words unless the question requires a table.
- Use the dedicated tools before using the flexible custom query tool.
- If no tool can answer the question, say so plainly rather than guessing.
"""

# Gemini tool wrappers

def sla_breach_by_team() -> str:
    """Which operational team has the highest SLA breach rate."""
    return tools.highest_sla_breach_team(df)


def resolution_time_by_team() -> str:
    """Which operational teams resolve tickets fastest on average."""
    return tools.fastest_resolution_team(df)


def csat_by_team() -> str:
    """Which operational teams have the lowest average CSAT score."""
    return tools.lowest_csat_team(df)


def ticket_volume_by_category() -> str:
    """Which reporting categories generate the most unique tickets."""
    return tools.highest_ticket_category(df)


def escalation_rate_by_team() -> str:
    """Which operational teams have the highest escalation rate."""
    return tools.highest_escalation_team(df)


def ticket_trend(period: str = "month") -> str:
    """
    Show ticket volume, average resolution time, and SLA breach rate over time.

    Use this for questions about trends, changes, improvement, deterioration,
    month-to-month performance, or quarter-to-quarter performance.

    Args:
        period: Either "month" or "quarter".
    """
    return tools.ticket_trend_over_time(df, period=period)


def holiday_comparison() -> str:
    """
    Compare ticket volume, resolution time, and SLA breach rate on holidays
    versus regular days.
    """
    return tools.holiday_vs_regular_day(df)


def performance_by_region() -> str:
    """
    Show ticket volume, average resolution time, and SLA breach rate by
    New Zealand region.
    """
    return tools.region_performance(df)


def custom_data_query(
    group_by: str,
    agg_column: str,
    agg_function: str,
    sort_order: str = "highest",
) -> str:
    """
    Answer an operational question not covered by a dedicated tool.

    Use this only when none of the dedicated tools fits the question.

    Examples include:
    - Average CSAT by channel
    - Unique ticket count by priority
    - Median resolution time by service area
    - Average customer tenure by region

    Args:
        group_by: Approved field used to group records, such as "channel",
            "priority", "region", "team", "service_area", or
            "reporting_category".
        agg_column: Approved field to aggregate, such as "csat_score",
            "resolution_time_hours", "ticket_id",
            "issue_complexity_score", or "customer_tenure_months".
        agg_function: One of "mean", "count", "nunique", "sum", or "median".
        sort_order: Either "highest" or "lowest".
    """
    return tools.custom_data_query(
        df,
        group_by=group_by,
        agg_column=agg_column,
        agg_function=agg_function,
        sort_order=sort_order,
    )


ALL_TOOLS = [
    sla_breach_by_team,
    resolution_time_by_team,
    csat_by_team,
    ticket_volume_by_category,
    escalation_rate_by_team,
    ticket_trend,
    holiday_comparison,
    performance_by_region,
    custom_data_query,
]


# Chainlit interface

@cl.on_chat_start
async def start():
    await cl.Message(
        content=f"""
# TechSolve Operations Assistant

The **2024–2025** analytics dataset is ready with **{len(df):,} rows**
and **{len(df.columns)} columns**.

Try asking:

- Which team has the highest SLA breach rate?
- What is the trend in ticket volume over the last few months?
- Does ticket performance change on public holidays?
- Which region is slowest to resolve tickets?
- Which category generates the most tickets?
- Which channel has the lowest average CSAT?

You can also ask other operational questions about the ticket data. The
assistant will use the most appropriate analysis tool where possible.
"""
    ).send()


@cl.on_message
async def handle_message(message: cl.Message):
    question = message.content.strip()

    if not question:
        await cl.Message(
            content="Please enter a question about the ticket data."
        ).send()
        return

    max_attempts = 3
    last_error = None

    status = cl.Message(content="🔍 Analysing your question...")
    await status.send()

    for attempt in range(max_attempts):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=question,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    tools=ALL_TOOLS,
                ),
            )

            await status.remove()

            response_text = response.text

            if not response_text:
                response_text = (
                    "The analysis completed, but Gemini did not return a "
                    "readable response. Please try rephrasing the question."
                )

            await cl.Message(content=response_text).send()
            return

        except Exception as error:
            last_error = error
            error_text = str(error)

            transient = any(
                marker in error_text
                for marker in (
                    "503",
                    "UNAVAILABLE",
                    "429",
                    "RESOURCE_EXHAUSTED",
                )
            )

            if transient and attempt < max_attempts - 1:
                await asyncio.sleep(2 ** attempt)
                continue

            break

    await status.remove()

    error_text = str(last_error)

    if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
        await cl.Message(
            content=(
                "The AI service has temporarily reached its API usage limit. "
                "Please try again shortly."
            )
        ).send()

    elif "503" in error_text or "UNAVAILABLE" in error_text:
        await cl.Message(
            content=(
                "Gemini is experiencing high demand right now. I retried "
                "automatically a few times. Please try the question again "
                "in a moment."
            )
        ).send()

    else:
        print(
            f"Unexpected error: "
            f"{type(last_error).__name__}: {last_error}"
        )

        await cl.Message(
            content=(
                "The request could not be completed because of an unexpected "
                "service error. Please try again or rephrase the question."
            )
        ).send()