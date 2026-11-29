"""Short- and long-term memory extraction and retrieval."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from uuid import uuid4


@dataclass
class MemoryItem:
    id: str
    category: str
    content: str
    created_at: str

    @classmethod
    def create(cls, category: str, content: str) -> "MemoryItem":
        return cls(uuid4().hex[:10], category, content.strip(), datetime.now(timezone.utc).isoformat())


PATTERNS = (
    ("偏好", re.compile(r"我(?:最)?喜欢(?:吃|玩|的)?[：: ]?([^，。！？!?]{1,30})")),
    ("项目", re.compile(r"我(?:最近|这几天)?(?:正在|在)?(?:做|准备|参加)[：: ]?([^，。！？!?]{2,40})")),
    ("重要事件", re.compile(r"我(?:今天|终于|刚刚|最近)?(?:完成了|成功了|通过了|拿到了)[：: ]?([^，。！？!?]{1,40})")),
    ("个人信息", re.compile(r"我叫[：: ]?([^，。！？!?]{1,20})")),
)


def extract_local(text: str) -> list[MemoryItem]:
    """Conservative extraction: only explicit first-person facts are retained."""
    results: list[MemoryItem] = []
    for category, pattern in PATTERNS:
        match = pattern.search(text.strip())
        if match:
            content = match.group(0).strip()
            if len(content) >= 3:
                results.append(MemoryItem.create(category, content))
    return results


def relevant_memories(items: list[dict], text: str, limit: int = 3) -> list[dict]:
    def tokens(value: str) -> set[str]:
        value = value.lower()
        result = set(re.findall(r"[a-z0-9_]{2,}", value))
        for chunk in re.findall(r"[\u4e00-\u9fff]+", value):
            result.update(chunk[index:index + 2] for index in range(max(1, len(chunk) - 1)))
        return result

    query_tokens = tokens(text)
    scored: list[tuple[int, int, dict]] = []
    for index, item in enumerate(items):
        content = str(item.get("content", "")).lower()
        score = len(query_tokens & tokens(content))
        scored.append((score, index, item))
    scored.sort(key=lambda row: (row[0], row[1]), reverse=True)
    positive = [item for score, _, item in scored if score > 0]
    return (positive or [item for _, _, item in scored])[:limit]


def deduplicate(existing: list[dict], additions: list[MemoryItem]) -> list[dict]:
    known = {str(item.get("content", "")).strip() for item in existing}
    merged = list(existing)
    for item in additions:
        if item.content not in known:
            merged.append(asdict(item))
            known.add(item.content)
    return merged[-50:]

