from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import chat, cron

app = FastAPI(title="Tourism Lead Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten to your widget domains in production
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(cron.router)


@app.get("/health")
def health():
    return {"status": "ok"}
