from supabase import create_client, Client
from config import settings
from models import Company, Lead, LeadData
from datetime import datetime, timedelta, timezone
from typing import Optional
import json

_client: Optional[Client] = None


def get_client() -> Client:
    global _client
    if _client is None:
        _client = create_client(settings.supabase_url, settings.supabase_service_key)
    return _client


# --- Companies ---

async def get_company_by_api_key(api_key: str) -> Optional[Company]:
    db = get_client()
    res = db.table("companies").select("*").eq("api_key", api_key).single().execute()
    if not res.data:
        return None
    return Company(**res.data)


# --- Conversations ---

async def get_or_create_conversation(session_id: str, company_id: str) -> dict:
    db = get_client()
    res = (
        db.table("conversations")
        .select("*")
        .eq("company_id", company_id)
        .eq("session_id", session_id)
        .execute()
    )
    if res.data:
        return res.data[0]

    new = (
        db.table("conversations")
        .insert({"company_id": company_id, "session_id": session_id})
        .execute()
    )
    return new.data[0]


async def update_conversation(
    conversation_id: str,
    messages: list,
    lead_data: dict,
    is_qualified: bool,
) -> None:
    db = get_client()
    db.table("conversations").update(
        {
            "messages": messages,
            "lead_data": lead_data,
            "is_qualified": is_qualified,
        }
    ).eq("id", conversation_id).execute()


# --- Leads ---

async def create_lead(company_id: str, conversation_id: str, data: LeadData) -> Lead:
    db = get_client()
    now = datetime.now(timezone.utc)
    row = {
        "company_id": company_id,
        "conversation_id": conversation_id,
        "name": data.name,
        "email": data.email,
        "phone": data.phone,
        "destination": data.destination,
        "travel_dates": data.travel_dates,
        "group_size": data.group_size,
        "budget": data.budget,
        "notes": data.notes,
        "qualified_at": now.isoformat(),
        "follow_up_1_send_at": (now + timedelta(days=1)).isoformat(),
        "follow_up_3_send_at": (now + timedelta(days=3)).isoformat(),
    }
    res = db.table("leads").insert(row).execute()
    return Lead(**res.data[0])


async def get_pending_followups(followup_number: int) -> list[Lead]:
    """Return leads due for a follow-up that haven't been sent yet."""
    db = get_client()
    now = datetime.now(timezone.utc).isoformat()

    if followup_number == 1:
        res = (
            db.table("leads")
            .select("*, companies(*)")
            .lte("follow_up_1_send_at", now)
            .is_("follow_up_1_sent_at", "null")
            .execute()
        )
    else:
        res = (
            db.table("leads")
            .select("*, companies(*)")
            .lte("follow_up_3_send_at", now)
            .is_("follow_up_3_sent_at", "null")
            .execute()
        )
    return res.data or []


async def mark_followup_sent(lead_id: str, followup_number: int) -> None:
    db = get_client()
    field = f"follow_up_{followup_number}_sent_at"
    db.table("leads").update({field: datetime.now(timezone.utc).isoformat()}).eq("id", lead_id).execute()
