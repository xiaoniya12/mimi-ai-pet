"""Experience and evolution rules. The LLM never controls these values."""

from __future__ import annotations

LEVEL_THRESHOLDS = (0, 35, 90, 170, 280)
FORMS = ("初生团子", "好奇幼崽", "元气伙伴", "暖心精灵", "星光守护者")
UNLOCKS = ("基础互动", "记忆回顾", "更多表情", "成长徽章", "星光形态")


def level_for_exp(exp: int) -> int:
    exp = max(0, int(exp))
    return max(i + 1 for i, threshold in enumerate(LEVEL_THRESHOLDS) if exp >= threshold)


def form_for_level(level: int) -> str:
    return FORMS[min(max(level, 1), len(FORMS)) - 1]


def next_level_progress(exp: int) -> tuple[int, int, float]:
    level = level_for_exp(exp)
    if level >= len(LEVEL_THRESHOLDS):
        return LEVEL_THRESHOLDS[-1], LEVEL_THRESHOLDS[-1], 1.0
    start, target = LEVEL_THRESHOLDS[level - 1], LEVEL_THRESHOLDS[level]
    return start, target, min(1.0, max(0.0, (exp - start) / (target - start)))

