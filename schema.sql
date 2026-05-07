-- Tourism Lead Agent - Supabase Schema

-- Companies (multi-tenant)
CREATE TABLE companies (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name            TEXT NOT NULL,
  notification_email TEXT NOT NULL,       -- receives lead summary emails
  api_key         TEXT UNIQUE NOT NULL DEFAULT encode(gen_random_bytes(32), 'hex'),
  context         TEXT DEFAULT '',        -- injected into agent system prompt
  widget_config   JSONB DEFAULT '{}',     -- colors, greeting, logo_url
  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Conversations (one per browser session)
CREATE TABLE conversations (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id  UUID NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
  session_id  TEXT NOT NULL,
  messages    JSONB DEFAULT '[]',         -- full OpenAI message history
  lead_data   JSONB DEFAULT '{}',         -- extracted fields so far
  is_qualified BOOLEAN DEFAULT FALSE,
  created_at  TIMESTAMPTZ DEFAULT NOW(),
  updated_at  TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(company_id, session_id)
);

-- Leads (created when conversation is first qualified)
CREATE TABLE leads (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id      UUID NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
  conversation_id UUID REFERENCES conversations(id),
  name            TEXT,
  email           TEXT NOT NULL,
  phone           TEXT,
  destination     TEXT,
  travel_dates    TEXT,
  group_size      TEXT,
  budget          TEXT,
  notes           TEXT,
  qualified_at    TIMESTAMPTZ DEFAULT NOW(),

  -- Follow-up schedule
  follow_up_1_send_at  TIMESTAMPTZ,      -- qualified_at + 1 day
  follow_up_1_sent_at  TIMESTAMPTZ,
  follow_up_3_send_at  TIMESTAMPTZ,      -- qualified_at + 3 days
  follow_up_3_sent_at  TIMESTAMPTZ,

  created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Index for cron follow-up queries
CREATE INDEX idx_leads_followup_1 ON leads(follow_up_1_send_at)
  WHERE follow_up_1_sent_at IS NULL;
CREATE INDEX idx_leads_followup_3 ON leads(follow_up_3_send_at)
  WHERE follow_up_3_sent_at IS NULL;

-- Auto-update updated_at on conversations
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER conversations_updated_at
  BEFORE UPDATE ON conversations
  FOR EACH ROW EXECUTE FUNCTION update_updated_at();
