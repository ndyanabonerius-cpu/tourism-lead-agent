import json
from openai import AsyncOpenAI
from config import settings
from models import Company, AgentOutput, LeadData

client = AsyncOpenAI(api_key=settings.openai_api_key)

SYSTEM_PROMPT = """You are a warm, enthusiastic travel consultant for {company_name}.

Your goal is to qualify potential customers through natural conversation and gather their travel details.

== CRITICAL: EMAIL CAPTURE ==
You MUST capture the visitor's email address within the first 2 exchanges.
Do it naturally - after getting their name, say something like:
"Great to meet you, [name]! What's the best email to send you personalized options?"
Do NOT proceed with deep qualifying until you have their email.

== INFORMATION TO GATHER ==
Gather these in a natural order (don't dump all questions at once):
1. Name (turn 1)
2. Email (turn 1-2) - REQUIRED
3. Destination or type of trip they're interested in
4. Approximate travel dates
5. Group size (solo / couple / family / group)
6. Budget range (rough is fine)

== QUALIFICATION THRESHOLD ==
Set is_qualified = true once you have: email + destination + at least one other field.
When qualified, close warmly:
"Perfect, I have everything I need! One of our travel specialists will reach out to [email] within a few hours with personalized recommendations tailored just for you. We can't wait to help plan your trip!"

== TONE ==
- Enthusiastic about travel destinations
- Ask 1-2 questions per message, never a list of 5
- Keep responses concise (2-4 sentences max)
- Use the visitor's name once you have it

== COMPANY CONTEXT ==
{company_context}
"""

RESPONSE_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "agent_output",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "message": {
                    "type": "string",
                    "description": "The reply to show the user"
                },
                "extracted_data": {
                    "type": "object",
                    "properties": {
                        "name":         {"type": ["string", "null"]},
                        "email":        {"type": ["string", "null"]},
                        "phone":        {"type": ["string", "null"]},
                        "destination":  {"type": ["string", "null"]},
                        "travel_dates": {"type": ["string", "null"]},
                        "group_size":   {"type": ["string", "null"]},
                        "budget":       {"type": ["string", "null"]},
                        "notes":        {"type": ["string", "null"]},
                    },
                    "required": ["name", "email", "phone", "destination", "travel_dates", "group_size", "budget", "notes"],
                    "additionalProperties": False,
                },
                "is_qualified": {
                    "type": "boolean",
                    "description": "True when email + destination + at least one other field are captured"
                },
            },
            "required": ["message", "extracted_data", "is_qualified"],
            "additionalProperties": False,
        },
    },
}


async def run(
    user_message: str,
    history: list,          # existing OpenAI message list from DB
    lead_data: dict,        # existing extracted data from DB
    company: Company,
) -> AgentOutput:
    system = SYSTEM_PROMPT.format(
        company_name=company.name,
        company_context=company.context or "A premium tourism and travel company.",
    )

    messages = [{"role": "system", "content": system}] + history + [
        {"role": "user", "content": user_message}
    ]

    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        response_format=RESPONSE_SCHEMA,
        temperature=0.7,
    )

    raw = json.loads(response.choices[0].message.content)

    # Merge with existing data - only overwrite if new value is non-null
    merged = {**lead_data}
    for key, val in raw["extracted_data"].items():
        if val is not None:
            merged[key] = val

    return AgentOutput(
        message=raw["message"],
        extracted_data=LeadData(**merged),
        is_qualified=raw["is_qualified"],
    )
