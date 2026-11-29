"""Mimi AI Streamlit entry point."""

from __future__ import annotations

import os
import json
from html import escape
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from ai.chat import ChatService
from ai.memory import deduplicate, extract_local
from game.growth import LEVEL_THRESHOLDS, UNLOCKS, next_level_progress
from game.pet import MOOD_LABELS, PetState
from storage.repository import DEFAULT_DATA, Repository

st.set_page_config(page_title="Mimi AI · 会成长的情绪宠物", page_icon="🐾", layout="wide")
load_dotenv()

# Streamlit Community Cloud stores values in st.secrets rather than a local .env.
for secret_name in ("DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL", "DEEPSEEK_MODEL", "MIMI_STORAGE_MODE"):
    try:
        secret_value = st.secrets.get(secret_name)
    except (FileNotFoundError, KeyError):
        secret_value = None
    if secret_value:
        os.environ.setdefault(secret_name, str(secret_value))

ROOT = Path(__file__).parent
REPO = Repository(os.getenv("MIMI_DATA_PATH", str(ROOT / "data" / "mimi_state.json")))
SESSION_STORAGE = os.getenv("MIMI_STORAGE_MODE", "json").strip().lower() == "session"
PET_ASSETS = {mood: ROOT / "assets" / "pets" / f"{mood}.svg" for mood in MOOD_LABELS}
st.markdown((ROOT / "assets" / "style.css").read_text(encoding="utf-8"), unsafe_allow_html=True)


def get_data() -> dict:
    if "game_data" not in st.session_state:
        st.session_state.game_data = (
            json.loads(json.dumps(DEFAULT_DATA, ensure_ascii=False)) if SESSION_STORAGE else REPO.load()
        )
    return st.session_state.game_data


def persist(data: dict, pet: PetState | None = None) -> None:
    if pet is not None:
        data["pet"] = pet.to_dict()
    if not SESSION_STORAGE:
        REPO.save(data)


def interact(action: str) -> None:
    data = get_data()
    pet = PetState.from_dict(data["pet"])
    reply = getattr(pet, action)()
    data["messages"] = [*data["messages"], {"role": "assistant", "content": reply, "kind": "interaction"}][-20:]
    persist(data, pet)


def adopt_pet() -> None:
    data = get_data()
    pet = PetState(
        name=st.session_state.get("adoption_name", "Mimi").strip() or "Mimi",
        personality=st.session_state.get("adoption_personality", "温柔型"),
    )
    data.update({"pet": pet.to_dict(), "messages": [], "memories": [], "adopted": True})
    persist(data)


def send_chat() -> None:
    user_text = st.session_state.get("chat_input", "").strip()
    if not user_text:
        return
    data = get_data()
    pet = PetState.from_dict(data["pet"])
    service = ChatService()
    result = service.respond(user_text, pet, data["messages"], data["memories"])
    pet.apply_chat(result.emotion.mood, result.emotion.intensity, result.reply)
    data["messages"] = [
        *data["messages"],
        {"role": "user", "content": user_text},
        {"role": "assistant", "content": result.reply, "mode": result.mode},
    ][-20:]
    data["memories"] = deduplicate(data["memories"], extract_local(user_text))
    persist(data, pet)
    st.session_state.last_chat_error = result.error
    st.session_state.last_chat_mode = result.mode


def delete_memory(memory_id: str) -> None:
    data = get_data()
    data["memories"] = [item for item in data["memories"] if str(item.get("id")) != memory_id]
    persist(data)


def reset_memories() -> None:
    data = get_data()
    data["memories"] = []
    data["messages"] = []
    persist(data)


def status_bar(label: str, value: int, color: str) -> None:
    st.markdown(
        f'<div class="stat-label"><span>{label}</span><b>{value}</b></div>'
        f'<div class="stat-track"><div class="stat-fill" style="width:{value}%;background:{color}"></div></div>',
        unsafe_allow_html=True,
    )


def render_landing(data: dict) -> None:
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.markdown('<div class="eyebrow">YOUR LITTLE AI COMPANION</div>', unsafe_allow_html=True)
        st.markdown('<h1 class="hero-title">遇见会记得你、<br><span>陪你长大的 Mimi</span></h1>', unsafe_allow_html=True)
        st.markdown(
            '<p class="hero-copy">它会感受文字里的情绪，珍藏你主动分享的重要故事，'
            '也会在每次摸摸、喂食与聊天里慢慢成长。</p>', unsafe_allow_html=True
        )
        with st.form("adopt_form"):
            st.text_input("给它取个名字", value="Mimi", max_chars=12, key="adoption_name")
            st.selectbox("选择初始性格", ["温柔型", "活泼型", "傲娇型"], key="adoption_personality")
            st.form_submit_button("领养我的 AI 宠物", use_container_width=True, on_click=adopt_pet)
        st.caption("情绪判断仅用于游戏模拟，不构成任何心理诊断。")
    with right:
        st.markdown('<div class="hero-pet">', unsafe_allow_html=True)
        st.image(str(PET_ASSETS["happy"]), use_column_width=True)
        st.markdown('<div class="float-chip chip-one">✦ 会记住重要的事</div><div class="float-chip chip-two">♡ 会陪你一起成长</div></div>', unsafe_allow_html=True)


def render_game(data: dict, pet: PetState) -> None:
    info, stage, chat = st.columns([0.8, 1.25, 1.15], gap="large")
    with info:
        st.markdown('<div class="panel-title">宠物档案</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="pet-name">{escape(pet.name)}</div><div class="pet-meta">Lv.{pet.level} · {escape(pet.form)} · {escape(pet.personality)}</div>', unsafe_allow_html=True)
        _, target, progress = next_level_progress(pet.exp)
        st.caption(f"成长经验 {pet.exp} / {target if pet.level < 5 else 'MAX'}")
        st.progress(progress)
        status_bar("快乐", pet.happiness, "linear-gradient(90deg,#ff9eb5,#ffca8a)")
        status_bar("精力", pet.energy, "linear-gradient(90deg,#77c6ff,#8ae0d0)")
        status_bar("亲密", pet.affection, "linear-gradient(90deg,#a78bfa,#e6a6ff)")
        api_ready = bool(os.getenv("DEEPSEEK_API_KEY", "").strip())
        mode_text = "DeepSeek AI 已连接" if api_ready else "本地陪伴演示模式"
        mode_class = "online" if api_ready else "local"
        st.markdown(f'<div class="mode-badge {mode_class}">● {mode_text}</div>', unsafe_allow_html=True)
        st.caption("未配置 Key 时，回复和情绪分析来自透明的本地规则。")

    with stage:
        st.markdown('<div class="panel-title center">互动空间</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="mood-pill">{MOOD_LABELS[pet.mood]}</div>', unsafe_allow_html=True)
        st.image(str(PET_ASSETS[pet.mood]), use_column_width=True)
        st.markdown(f'<div class="speech">{escape(pet.last_message)}</div>', unsafe_allow_html=True)
        cols = st.columns(4)
        actions = [("🍓 喂食", "feed"), ("🫳 摸摸", "touch"), ("🎾 玩耍", "play"), ("🌙 陪伴", "accompany")]
        for column, (label, action) in zip(cols, actions):
            with column:
                st.button(label, key=f"action_{action}", use_container_width=True, on_click=interact, args=(action,))

    with chat:
        st.markdown('<div class="panel-title">和 Mimi 聊天</div>', unsafe_allow_html=True)
        st.caption("最近 20 条对话会作为短期上下文")
        with st.container(height=430, border=False):
            if not data["messages"]:
                st.markdown('<div class="empty-chat">说说今天发生的事吧。<br>Mimi 正竖着耳朵等你。</div>', unsafe_allow_html=True)
            for message in data["messages"]:
                with st.chat_message(message["role"], avatar="🐾" if message["role"] == "assistant" else "🙂"):
                    st.write(message["content"])
        with st.form("chat_form", clear_on_submit=True):
            st.text_input("消息", placeholder="例如：我最近正在准备一个 AI 比赛……", label_visibility="collapsed", max_chars=500, key="chat_input")
            st.form_submit_button("发送", use_container_width=True, on_click=send_chat)
        if st.session_state.get("last_chat_error"):
            st.warning("本次 DeepSeek 调用失败，已切换本地模式。详情：" + st.session_state.last_chat_error)


def render_memories(data: dict) -> None:
    st.markdown("## Mimi 的记忆盒")
    st.write("这里只保存你主动表达的偏好、项目与重要事件；普通闲聊不会永久保存。")
    memories = data["memories"]
    if not memories:
        st.info("记忆盒还是空的。试着说：“我最近正在准备一个 AI 比赛。”")
    for index, item in enumerate(reversed(memories)):
        col, button = st.columns([8, 1])
        with col:
            st.markdown(f'<div class="memory-card"><b>{escape(str(item.get("category", "回忆")))}</b><br>{escape(str(item.get("content", "")))}</div>', unsafe_allow_html=True)
        with button:
            memory_id = str(item.get("id", index))
            st.button("删除", key=f"delete_memory_{memory_id}", on_click=delete_memory, args=(memory_id,))
    st.divider()
    confirm = st.checkbox("我确认清空全部长期记忆和近期对话")
    st.button("重置记忆", disabled=not confirm, on_click=reset_memories)


def render_growth(pet: PetState) -> None:
    st.markdown("## 成长旅程")
    st.write(f"{escape(pet.name)} 当前是 **Lv.{pet.level} · {pet.form}**，累计获得 **{pet.exp} EXP**。")
    _, _, progress = next_level_progress(pet.exp)
    st.progress(progress)
    columns = st.columns(5)
    for index, column in enumerate(columns, start=1):
        with column:
            reached = pet.level >= index
            st.markdown(
                f'<div class="growth-card {"reached" if reached else "locked"}">'
                f'<div class="growth-level">Lv.{index}</div><b>{["初生", "幼年", "成长", "成熟", "进化"][index-1]}</b>'
                f'<small>{LEVEL_THRESHOLDS[index-1]} EXP<br>{UNLOCKS[index-1]}</small></div>',
                unsafe_allow_html=True,
            )
    st.info("升级由固定游戏规则计算；DeepSeek 只负责语言与情绪表达，无法直接修改经验或属性。")


data = get_data()
if not data.get("adopted"):
    render_landing(data)
else:
    pet = PetState.from_dict(data["pet"])
    top_left, top_right = st.columns([3, 1])
    with top_left:
        st.markdown('<div class="brand">Mimi <span>AI</span><small>会成长的情绪宠物</small></div>', unsafe_allow_html=True)
    with top_right:
        page = st.radio("页面", ["互动", "记忆", "成长"], horizontal=True, label_visibility="collapsed")
    st.markdown('<div class="top-rule"></div>', unsafe_allow_html=True)
    if page == "互动":
        render_game(data, pet)
    elif page == "记忆":
        render_memories(data)
    else:
        render_growth(pet)

