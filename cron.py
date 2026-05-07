"""
Follow-up cron endpoint.

Hit POST /cron/process-followups with the CRON_SECRET header every hour.
Works with Supabase pg_cron, Railway cron, GitHub Actions, or any scheduler.
"""
from fastapi import APIRouter, Header, HTTPException
import database
import email_service
from models import Lead, Company
import os

router = APIRouter(prefix="/cron", tags=["cron"])

CRON_SECRET = os.getenv("CRON_SECRET", "")


def _auth(secret: str):
    if CRON_SECRET and secret != CRON_SECRET:
        raise HTTPException(status_code=401, detail="Invalid cron secret")


@router.post("/process-followups")
async def process_followups(x_cron_secret: str = Header("", alias="X-Cron-Secret")):
    _auth(x_cron_secret)

    sent_1 = sent_3 = 0

    # Day-1 follow-ups
    for row in await database.get_pending_followups(1):
        lead = Lead(**{k: v for k, v in row.items() if k != "companies"})
        company = Company(**row["companies"])
        await email_service.send_followup(lead, company, day=1)
        await database.mark_followup_sent(lead.id, 1)
        sent_1 += 1

    # Day-3 follow-ups
    for row in await database.get_pending_followups(3):
        lead = Lead(**{k: v for k, v in row.items() if k != "companies"})
        company = Company(**row["companies"])
        await email_service.send_followup(lead, company, day=3)
        await database.mark_followup_sent(lead.id, 3)
        sent_3 += 1

    return {"sent_day_1": sent_1, "sent_day_3": sent_3}
