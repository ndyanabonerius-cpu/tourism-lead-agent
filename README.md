# Tourism Lead Agent

AI-powered lead qualification chat widget for tourism companies.

## What it does

1. **Chat widget** - embeds on any tourism website via a single `<script>` tag
2. **Qualifies leads** - collects name, email, destination, travel dates, group size, budget
3. **Handoff email** - sends the tourism company a formatted lead summary the moment a lead is qualified
4. **Follow-up sequence** - automatically emails the lead at day 1 and day 3

## Architecture

```
Widget (React, IIFE bundle)
    ↓  POST /chat  (X-API-Key: company key)
FastAPI Backend
    ↓
OpenAI GPT-4o  →  Supabase (conversations + leads)
                        ↓
               Resend (handoff email + follow-ups)
```

## Stack

| Layer       | Tech                  |
|-------------|-----------------------|
| Widget      | React 18, Vite (IIFE) |
| Backend     | FastAPI + Python 3.11 |
| LLM         | OpenAI GPT-4o         |
| Database    | Supabase (Postgres)   |
| Email       | Resend                |

---

## Setup

### 1. Database

Run `supabase/schema.sql` in your Supabase SQL editor.

### 2. Backend

```bash
cd backend
cp .env.example .env
# fill in your keys
pip install -r requirements.txt
uvicorn main:app --reload
```

### 3. Widget

```bash
cd widget
npm install
VITE_API_URL=https://your-backend.com npm run build
# outputs dist/travel-lead-widget.iife.js
```

### 4. Embed on a client site

```html
<script
  src="https://your-cdn.com/travel-lead-widget.iife.js"
  data-api-key="COMPANY_API_KEY"
  data-company-name="Sunshine Tours"
  data-accent-color="#f97316"
  data-greeting="Hi! Where are you dreaming of traveling?"
></script>
```

### 5. Follow-up cron

Hit `POST /cron/process-followups` every hour with header `X-Cron-Secret: YOUR_SECRET`.

Options:
- **Supabase pg_cron** - `SELECT cron.schedule('followups', '0 * * * *', $$SELECT net.http_post(...)$$)`
- **Railway** - add a cron service
- **GitHub Actions** - schedule workflow every hour

---

## Multi-tenancy

Each tourism company gets:
- A row in the `companies` table
- A unique `api_key` (auto-generated)
- Their own `notification_email` and `context` for the agent

Create a company via Supabase dashboard or a seed script.

---

## Customization per company

| `data-*` attribute   | Description                    | Default         |
|----------------------|--------------------------------|-----------------|
| `data-api-key`       | Company API key (required)     | -               |
| `data-company-name`  | Widget header title            | Travel Assistant|
| `data-accent-color`  | Brand color (hex)              | #2563eb         |
| `data-greeting`      | Opening message                | Auto-generated  |
