from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# --- API request/response models ---

class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    message: str
    is_qualified: bool = False


# --- Internal data models ---

class LeadData(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    destination: Optional[str] = None
    travel_dates: Optional[str] = None
    group_size: Optional[str] = None
    budget: Optional[str] = None
    notes: Optional[str] = None


class AgentOutput(BaseModel):
    """Structured output from the LLM on every turn."""
    message: str                    # reply to show the user
    extracted_data: LeadData        # any new fields parsed this turn
    is_qualified: bool = False      # true = ready to hand off


class Company(BaseModel):
    id: str
    name: str
    notification_email: str
    api_key: str
    context: str = ""
    widget_config: dict = {}


class Lead(BaseModel):
    id: str
    company_id: str
    conversation_id: Optional[str]
    name: Optional[str]
    email: str
    phone: Optional[str]
    destination: Optional[str]
    travel_dates: Optional[str]
    group_size: Optional[str]
    budget: Optional[str]
    notes: Optional[str]
    qualified_at: Optional[datetime]
