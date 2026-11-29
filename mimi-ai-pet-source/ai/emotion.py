"""Transparent local emotion analysis used when DeepSeek is unavailable."""

from __future__ import annotations

from dataclasses import dataclass

from game.pet import Mood


@dataclass(frozen=True)
class EmotionResult:
    mood: Mood
    intensity: float


LEXICON: dict[Mood, tuple[str, ...]] = {
    "excited": ("太棒", "成功", "赢了", "终于", "激动", "突破", "好耶"),
    "happy": ("开心", "高兴", "喜欢", "幸福", "顺利", "谢谢", "爱你"),
    "sad": ("难过", "伤心", "哭", "失败", "失落", "不开心", "痛苦"),
    "angry": ("生气", "愤怒", "讨厌", "气死", "烦死", "可恶"),
    "lonely": ("孤独", "孤单", "没人", "一个人", "想念", "寂寞"),
    "sleepy": ("困", "累", "疲惫", "熬夜", "想睡", "没精神"),
    "calm": ("平静", "还好", "普通", "今天", "你好"),
}


def analyze_local(text: str) -> EmotionResult:
    cleaned = text.strip().lower()
    scores = {mood: sum(1 for word in words if word in cleaned) for mood, words in LEXICON.items()}
    best = max(scores, key=scores.get)
    count = scores[best]
    if count == 0:
        return EmotionResult("calm", 0.35)
    punctuation_boost = 0.12 if any(mark in cleaned for mark in ("!", "！", "?", "？")) else 0
    return EmotionResult(best, min(1.0, 0.45 + 0.2 * (count - 1) + punctuation_boost))

