"""
Local chat backend used by the Android WebView.
Exposes POST /api/chat -> {reply: str}
"""
from __future__ import annotations

import os
import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

CORE_DIR = Path(__file__).resolve().parent / "core"
import sys
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from assistant import Assistant, AssistantConfig, load_config  # noqa: E402

CONFIG_PATH = str(CORE_DIR.parent / "config" / "assistant.json")
app = FastAPI(title="Personal AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    text: str


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/chat")
def chat(req: ChatRequest) -> JSONResponse:
    assistant = Assistant(load_config(CONFIG_PATH))
    reply = assistant.chat(req.text)
    return JSONResponse({"reply": reply})


def main() -> None:
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)


if __name__ == "__main__":
    main()
