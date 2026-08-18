"""
Personal AI assistant core.
Platform-agnostic logic: model backend, chat loop, optional TTS hook.
"""
from __future__ import annotations

import os
import json
import urllib.request
import urllib.error
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Message:
    role: str
    content: str


@dataclass
class AssistantConfig:
    model_provider: str = "openrouter"
    model: str = "mistralai/mistral-7b-instruct"
    system_prompt: str = (
        "You are a helpful personal AI assistant. "
        "Be concise, direct, and action-oriented."
    )
    max_history: int = 20
    tts_enabled: bool = False
    stt_enabled: bool = False
    openrouter_api_key: str = ""


class Assistant:
    def __init__(self, config: Optional[AssistantConfig] = None) -> None:
        self.config = config or AssistantConfig()
        self.history: list[Message] = []

    def _build_prompt(self, user_message: str) -> list[dict]:
        messages = [{"role": "system", "content": self.config.system_prompt}]
        for m in self.history[-self.config.max_history :]:
            messages.append({"role": m.role, "content": m.content})
        messages.append({"role": "user", "content": user_message})
        return messages

    def chat(self, user_message: str) -> str:
        prompt = self._build_prompt(user_message)
        reply = self._call_model(prompt)
        self.history.append(Message(role="user", content=user_message))
        self.history.append(Message(role="assistant", content=reply))
        return reply

    def _call_model(self, messages: list[dict]) -> str:
        key = (self.config.openrouter_api_key or "").strip()
        model = (self.config.model or "").strip()
        if not key or not model:
            last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
            return f"[missing key/model] {last_user}"

        body = {
            "model": model,
            "messages": messages,
            "max_tokens": 256,
            "temperature": 0.2,
        }
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
                "HTTP-Referer": "https://personal-ai.local",
                "X-Title": "Personal AI",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                return payload["choices"][0]["message"]["content"].strip()
        except Exception as e:
            return f"[model error: {e}]"

    def reset(self) -> None:
        self.history.clear()


def load_config(path: str) -> AssistantConfig:
    if not os.path.exists(path):
        return AssistantConfig()
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return AssistantConfig(**data)


def save_config(path: str, config: AssistantConfig) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(config.__dict__, f, indent=2)
