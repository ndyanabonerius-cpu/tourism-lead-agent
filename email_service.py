import httpx
from config import settings
from models import Company, Lead


async def _send(to: str, subject: str, html: str, from_name: str = None) -> None:
    """Send email via SendGrid."""
    sender = from_name or settings.from_name
    async with httpx.AsyncClient() as client:
        res = await client.post(
            "https://api.sendgrid.com/v3/mail/send",
            headers={
                "Authorization": f"Bearer {settings.sendgrid_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "personalizations": [{"to": [{"email": to}]}],
                "from": {"email": settings.from_email, "name": sender},
                "subject": subject,
                "content": [{"type": "text/html", "value": html}],
            },
            timeout=10,
        )
        res.raise_for_status()


def _lead_summary_html(company: Company, lead: Lead) -> str:
    fields = [
        ("Name",          lead.name),
        ("Email",         lead.email),
        ("Phone",         lead.phone),
        ("Destination",   lead.destination),
        ("Travel Dates",  lead.travel_dates),
        ("Group Size",    lead.group_size),
        ("Budget",        lead.budget),
        ("Notes",         lead.notes),
    ]
    rows = "".join(
        f"<tr><td style='padding:8px 12px;font-weight:600;color:#555;white-space:nowrap'>{label}</td>"
        f"<td style='padding:8px 12px;color:#222'>{value}</td></tr>"
        for label, value in fields if value
    )
    return f"""
    <div style="font-family:sans-serif;max-width:600px;margin:auto">
      <h2 style="color:#2563eb">New Lead - {company.name}</h2>
      <p style="color:#555">A new lead was qualified via your travel chat widget.</p>
      <table style="width:100%;border-collapse:collapse;background:#f9fafb;border-radius:8px;overflow:hidden">
        {rows}
      </table>
      <p style="margin-top:24px;color:#888;font-size:13px">
        Qualified at {lead.qualified_at.strftime('%Y-%m-%d %H:%M UTC') if lead.qualified_at else 'now'}
      </p>
    </div>
    """


def _followup_html(lead: Lead, company: Company, day: int) -> str:
    subject_line = "Still dreaming about your trip?" if day == 1 else "Your perfect trip is just one step away"
    return f"""
    <div style="font-family:sans-serif;max-width:600px;margin:auto">
      <h2 style="color:#2563eb">{subject_line}</h2>
      <p>Hi {lead.name or 'there'},</p>
      <p>
        {"We wanted to check in - are you still thinking about" if day == 1 else "We'd love to help you make"}
        {f'your trip to <strong>{lead.destination}</strong>' if lead.destination else 'your upcoming trip'}
        {"happen?" if day == 3 else "?"}
      </p>
      <p>Our travel specialists are ready to put together a personalized itinerary for you.
         Just reply to this email - we'd love to chat.</p>
      <p>Warm regards,<br><strong>{company.name}</strong></p>
    </div>
    """


async def send_lead_summary(company: Company, lead: Lead) -> None:
    await _send(
        to=company.notification_email,
        subject=f"New lead: {lead.name or lead.email} ({lead.destination or 'destination TBD'})",
        html=_lead_summary_html(company, lead),
    )


async def send_followup(lead: Lead, company: Company, day: int) -> None:
    subjects = {
        1: "Still dreaming about your trip?",
        3: "Your perfect trip is just one step away",
    }
    await _send(
        to=lead.email,
        from_name=company.name,
        subject=subjects[day],
        html=_followup_html(lead, company, day),
    )
