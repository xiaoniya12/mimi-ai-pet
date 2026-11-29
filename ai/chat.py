"""DeepSeek chat adapter with an honest, deterministic fallback mode."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any

from ai.emotion import EmotionResult, analyze_local
from ai.memory import relevant_memories
from game.pet import MOOD_LABELS, PetState, VALID_MOODS


@dataclass(frozen=True)
class ChatResult:
    reply: str
    emotion: EmotionResult
    mode: str
    error: str | None = None


class ChatService:
    def __init__(self, api_key: str | None = None, client: Any | None = None) -> None:
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY", "").strip()
        self._client = client

    @property
    def api_available(self) -> bool:
        return bool(self.api_key or self._client)

    def respond(
        self,
        user_text: str,
        pet: PetState,
        messages: list[dict],
        memories: list[dict],
    ) -> ChatResult:
        local_emotion = analyze_local(user_text)
        if not self.api_available:
            return ChatResult(self._local_reply(user_text, local_emotion, memories, pet), local_emotion, "local")
        try:
            payload = self._call_deepseek(user_text, pet, messages, memories)
            mood = payload.get("mood", local_emotion.mood)
            if mood not in VALID_MOODS:
                mood = local_emotion.mood
            intensity = min(1.0, max(0.0, float(payload.get("intensity", local_emotion.intensity))))
            reply = str(payload.get("reply", "")).strip()
            if not reply:
                raise ValueError("DeepSeek 返回了空回复")
            return ChatResult(reply[:500], EmotionResult(mood, intensity), "deepseek")
        except Exception as exc:  # Availability must never break the game loop.
            error = f"{type(exc).__name__}: {exc}"
            return ChatResult(self._local_reply(user_text, local_emotion, memories, pet), local_emotion, "local", error)

    def _call_deepseek(self, user_text: str, pet: PetState, messages: list[dict], memories: list[dict]) -> dict:
        client = self._client
        if client is None:
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError("尚未安装 openai 依赖，请执行 pip install -r requirements.txt") from exc
            client = OpenAI(api_key=self.api_key, base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"))

        recalled = relevant_memories(memories, user_text)
        memory_text = "\n".join(f"- {item.get('content', '')}" for item in recalled) or "- 暂无长期记忆"
        system = f"""你是 AI 情绪宠物 {pet.name}，性格是{pet.personality}，当前情绪是{MOOD_LABELS[pet.mood]}。
你不是通用助手；请像亲密的小宠物一样，用 1-3 句中文自然回应，多关心、少说教。
只能使用下列玩家明确分享过的记忆，绝不能编造：
{memory_text}
分析玩家文字带来的宠物情绪，只能从 happy,sad,excited,angry,lonely,sleepy,calm 中选择。
输出严格 JSON：{{"mood":"calm","intensity":0.5,"reply":"..."}}。intensity 范围 0 到 1。
不要进行心理诊断，也不要输出游戏数值。"""
        history = [
            {"role": item.get("role", "user"), "content": str(item.get("content", ""))[:800]}
            for item in messages[-8:]
            if item.get("role") in ("user", "assistant")
        ]
        completion = client.chat.completions.create(
            model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
            messages=[{"role": "system", "content": system}, *history, {"role": "user", "content": user_text}],
            response_format={"type": "json_object"},
            temperature=0.8,
            max_tokens=300,
        )
        content = completion.choices[0].message.content
        return json.loads(content)

    @staticmethod
    def _local_reply(user_text: str, emotion: EmotionResult, memories: list[dict], pet: PetState) -> str:
        openings = {
            "excited": "哇！听起来是个值得蹦起来庆祝的好消息！",
            "happy": "看到你开心，我的心情也亮晶晶的～",
            "sad": "我听见你的难过了。先靠近一点，我陪着你。",
            "angry": "呼……这确实让人很生气。先和我一起慢慢呼口气吧。",
            "lonely": "现在不是你一个人啦，我就在这里看着你。",
            "sleepy": "辛苦啦，累的时候休息不是偷懒。要不要和我安静待一会儿？",
            "calm": "嗯嗯，我在认真听。能和你聊这些，我很开心。",
        }
        recalled = relevant_memories(memories, user_text, limit=1)
        if recalled and any(word in user_text for word in ("比赛", "项目", "喜欢", "还记得")):
            return f"{openings[emotion.mood]} 我还记得你说过：{recalled[0].get('content', '')}"
        return openings[emotion.mood]

