"""
Android entrypoint for Personal Ai.
Uses Kivy for UI and delegates assistant logic to the core module.
"""
from __future__ import annotations

import os
import sys

# Make core importable when packaged by Buildozer
CORE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "core"))
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)

from assistant import Assistant, AssistantConfig, load_config  # noqa: E402

from kivy.app import App  # noqa: E402
from kivy.uix.boxlayout import BoxLayout  # noqa: E402
from kivy.uix.textinput import TextInput  # noqa: E402
from kivy.uix.button import Button  # noqa: E402
from kivy.uix.scrollview import ScrollView  # noqa: E402
from kivy.uix.label import Label  # noqa: E402
from kivy.core.window import Window  # noqa: E402

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "assistant.json")


class ChatBubble(BoxLayout):
    pass


class MainScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.assistant = Assistant(load_config(CONFIG_PATH))

        self.scroll = ScrollView()
        self.history = BoxLayout(orientation="vertical", size_hint_y=None)
        self.history.bind(minimum_height=self.history.setter("height"))
        self.scroll.add_widget(self.history)

        self.input = TextInput(
            hint_text="Type a message...", multiline=False, size_hint_y=None, height="48dp"
        )
        self.input.bind(on_text_validate=self._send)

        self.send_btn = Button(text="Send", size_hint_x=None, width="96dp")
        self.send_btn.bind(on_release=self._send)

        row = BoxLayout(size_hint_y=None, height="48dp", spacing="8dp")
        row.add_widget(self.input)
        row.add_widget(self.send_btn)

        self.add_widget(self.scroll)
        self.add_widget(row)

    def _send(self, *_):
        text = self.input.text.strip()
        if not text:
            return
        self.input.text = ""
        self._append("You", text, align="left")
        reply = self.assistant.chat(text)
        self._append("Assistant", reply, align="right")

    def _append(self, sender, text, align="left"):
        bubble = BoxLayout(size_hint_y=None, height="40dp", padding="4dp")
        lbl = Label(text=f"{sender}: {text}", halign=align, valign="middle")
        lbl.bind(width=lambda *_: lbl.setter("text_size")(lbl, (lbl.width, None)))
        bubble.add_widget(lbl)
        self.history.add_widget(bubble)


class PersonalAiApp(App):
    def build(self):
        Window.clearcolor = (0.08, 0.08, 0.12, 1)
        return MainScreen()


if __name__ == "__main__":
    PersonalAiApp().run()
