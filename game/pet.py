"""Pet state and deterministic interaction rules."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Literal

from .growth import form_for_level, level_for_exp

Mood = Literal["happy", "sad", "excited", "angry", "lonely", "sleepy", "calm"]
VALID_MOODS: tuple[Mood, ...] = ("happy", "sad", "excited", "angry", "lonely", "sleepy", "calm")
MOOD_LABELS = {
    "happy": "开心", "sad": "伤心", "excited": "兴奋", "angry": "生气",
    "lonely": "孤独", "sleepy": "困倦", "calm": "平静",
}


def clamp(value: int) -> int:
    return max(0, min(100, int(value)))


@dataclass
class PetState:
    name: str = "Mimi"
    personality: str = "温柔型"
    exp: int = 0
    happiness: int = 70
    energy: int = 70
    affection: int = 30
    mood: Mood = "calm"
    last_message: str = "你好呀，我是 Mimi。以后请多多关照！"
    updated_at: str = ""

    @property
    def level(self) -> int:
        return level_for_exp(self.exp)

    @property
    def form(self) -> str:
        return form_for_level(self.level)

    def normalize(self) -> None:
        self.exp = max(0, int(self.exp))
        self.happiness = clamp(self.happiness)
        self.energy = clamp(self.energy)
        self.affection = clamp(self.affection)
        if self.mood not in VALID_MOODS:
            self.mood = "calm"

    def touch(self) -> str:
        self.happiness = clamp(self.happiness + 8)
        self.affection = clamp(self.affection + 3)
        self.exp += 3
        self.mood = "happy"
        return self._finish("你的手心暖暖的，再摸摸我嘛～")

    def feed(self) -> str:
        self.energy = clamp(self.energy + 18)
        self.happiness = clamp(self.happiness + 4)
        self.exp += 2
        self.mood = "happy"
        return self._finish("嗷呜！好吃，能量满满啦！")

    def play(self) -> str:
        if self.energy < 12:
            self.mood = "sleepy"
            return self._finish("我很想陪你玩，可是眼皮快合上啦……先让我歇一会儿吧。")
        self.energy = clamp(self.energy - 12)
        self.happiness = clamp(self.happiness + 12)
        self.affection = clamp(self.affection + 6)
        self.exp += 8
        self.mood = "excited"
        return self._finish("接住啦！和你一起玩最开心！")

    def accompany(self) -> str:
        self.affection = clamp(self.affection + 4)
        self.energy = clamp(self.energy + 5)
        self.exp += 2
        self.mood = "calm"
        return self._finish("什么都不做也很好，我喜欢这样陪着你。")

    def apply_chat(self, mood: Mood, intensity: float, reply: str) -> None:
        """Apply bounded game effects from analyzed text; the model supplies no numbers."""
        if mood not in VALID_MOODS:
            mood = "calm"
        intensity = min(1.0, max(0.0, float(intensity)))
        self.mood = mood
        self.exp += 4
        self.affection = clamp(self.affection + 2)
        if mood in ("happy", "excited"):
            self.happiness = clamp(self.happiness + 3 + round(4 * intensity))
        elif mood in ("sad", "angry", "lonely"):
            self.happiness = clamp(self.happiness - round(2 * intensity))
        self.energy = clamp(self.energy - 1)
        self._finish(reply)

    def _finish(self, message: str) -> str:
        self.normalize()
        self.last_message = message
        self.updated_at = datetime.now(timezone.utc).isoformat()
        return message

    def to_dict(self) -> dict:
        self.normalize()
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "PetState":
        allowed = cls.__dataclass_fields__.keys()
        state = cls(**{key: value for key, value in data.items() if key in allowed})
        state.normalize()
        return state

