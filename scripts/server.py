"""
Local chat backend used by the Android WebView.
Exposes POST /api/chat -> {reply: str}
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

CORE_DIR = Path(__file__).resolve().parent / "core"
import sys
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from assistant import Assistant, AssistantConfig, load_config, save_config  # noqa: E402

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


class SettingsRequest(BaseModel):
    openrouter_api_key: Optional[str] = None
    model: Optional[str] = None
    wake_word: Optional[str] = None


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/chat")
def chat(req: ChatRequest) -> JSONResponse:
    assistant = Assistant(load_config(CONFIG_PATH))
    reply = assistant.chat(req.text)
    return JSONResponse({"reply": reply})


@app.get("/api/settings")
def get_settings() -> JSONResponse:
    cfg = load_config(CONFIG_PATH)
    return JSONResponse({
        "openrouter_api_key": cfg.openrouter_api_key or "",
        "model": cfg.model or "",
        "wake_word": "hey personal",
        "system_prompt": cfg.system_prompt or ""
    })


@app.post("/api/settings")
def update_settings(req: SettingsRequest) -> JSONResponse:
    cfg = load_config(CONFIG_PATH)
    if req.openrouter_api_key is not None:
        cfg.openrouter_api_key = req.openrouter_api_key.strip()
    if req.model is not None:
        cfg.model = req.model.strip()
    if req.wake_word is not None:
        # Persist wake_word in config for the service to read.
        # We add an extra field to assistant.json; extra JSON keys are ignored by AssistantConfig.
        path = Path(CONFIG_PATH)
        data = json.loads(path.read_text(encoding="utf-8"))
        data["wake_word"] = req.wake_word.strip()
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return JSONResponse({"ok": True})
    save_config(CONFIG_PATH, cfg)
    return JSONResponse({"ok": True})


def main() -> None:
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)


if __name__ == "__main__":
    main()
