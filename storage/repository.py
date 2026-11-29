"""Atomic JSON persistence suitable for a single-user MVP demo."""

from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from game.pet import PetState

DEFAULT_DATA = {"pet": PetState().to_dict(), "messages": [], "memories": [], "adopted": False}


class Repository:
    def __init__(self, path: str | Path = "data/mimi_state.json") -> None:
        self.path = Path(path)

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return json.loads(json.dumps(DEFAULT_DATA, ensure_ascii=False))
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return json.loads(json.dumps(DEFAULT_DATA, ensure_ascii=False))
        result = json.loads(json.dumps(DEFAULT_DATA, ensure_ascii=False))
        result.update(data if isinstance(data, dict) else {})
        result["pet"] = PetState.from_dict(result.get("pet", {})).to_dict()
        result["messages"] = list(result.get("messages", []))[-20:]
        result["memories"] = list(result.get("memories", []))[-50:]
        return result

    def save(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(data, ensure_ascii=False, indent=2)
        with NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False, suffix=".tmp") as handle:
            handle.write(payload)
            temp_path = Path(handle.name)
        os.replace(temp_path, self.path)

    def reset_memories(self, data: dict[str, Any]) -> None:
        data["memories"] = []
        data["messages"] = []
        self.save(data)

