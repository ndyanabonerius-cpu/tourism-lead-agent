from fastapi import APIRouter, Header, HTTPException
from models import ChatRequest, ChatResponse, LeadData
import database
import agent
import email_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    x_api_key: str = Header(..., alias="X-API-Key"),
):
    # Authenticate company
    company = await database.get_company_by_api_key(x_api_key)
    if not company:
        raise HTTPException(status_code=401, detail="Invalid API key")

    # Load or create conversation
    conversation = await database.get_or_create_conversation(body.session_id, company.id)
    was_qualified = conversation.get("is_qualified", False)

    # Run the agent
    result = await agent.run(
        user_message=body.message,
        history=conversation.get("messages", []),
        lead_data=conversation.get("lead_data", {}),
        company=company,
    )

    # Build updated message history
    updated_messages = conversation.get("messages", []) + [
        {"role": "user",      "content": body.message},
        {"role": "assistant", "content": result.message},
    ]

    # Persist conversation
    await database.update_conversation(
        conversation_id=conversation["id"],
        messages=updated_messages,
        lead_data=result.extracted_data.model_dump(exclude_none=True),
        is_qualified=result.is_qualified,
    )

    # On first qualification: create lead + send handoff email
    if result.is_qualified and not was_qualified:
        lead = await database.create_lead(
            company_id=company.id,
            conversation_id=conversation["id"],
            data=result.extracted_data,
        )
        await email_service.send_lead_summary(company, lead)

    return ChatResponse(message=result.message, is_qualified=result.is_qualified)
