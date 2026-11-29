from ai.memory import deduplicate, extract_local, relevant_memories


def test_only_explicit_fact_is_extracted():
    assert extract_local("天气不错") == []
    items = extract_local("我最近正在准备一个 AI 比赛。")
    assert items and items[0].category == "项目"


def test_memory_dedup_and_retrieval():
    items = extract_local("我喜欢吃草莓蛋糕。")
    stored = deduplicate([], items)
    assert len(deduplicate(stored, items)) == 1
    stored.append({"content": "我正在准备 AI 比赛", "category": "项目"})
    stored.append({"content": "我喜欢草莓", "category": "偏好"})
    assert "比赛" in relevant_memories(stored, "比赛让我很累")[0]["content"]

