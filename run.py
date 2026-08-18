"""
Cross-platform runner for Personal AI.
Run with: python run.py
"""
from __future__ import annotations

import os
import sys

CORE_DIR = os.path.join(os.path.dirname(__file__), "core")
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)

from assistant import Assistant, AssistantConfig, load_config  # noqa: E402


def main() -> None:
    config_path = os.path.join(os.path.dirname(__file__), "config", "assistant.json")
    assistant = Assistant(load_config(config_path))
    print("Personal AI — type 'quit' to exit")
    while True:
        text = input("You: ").strip()
        if text.lower() in {"quit", "exit"}:
            break
        if not text:
            continue
        print("Assistant:", assistant.chat(text))


if __name__ == "__main__":
    main()
