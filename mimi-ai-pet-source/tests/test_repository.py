from pathlib import Path
from tempfile import TemporaryDirectory

from storage.repository import Repository


def test_persistence_round_trip_and_memory_reset():
    Path("data").mkdir(exist_ok=True)
    with TemporaryDirectory(dir="data") as temp_dir:
        repo = Repository(Path(temp_dir) / "state.json")
        data = repo.load()
        data["pet"]["name"] = "团团"
        data["memories"] = [{"content": "我喜欢草莓"}]
        repo.save(data)
        assert repo.load()["pet"]["name"] == "团团"
        repo.reset_memories(data)
        assert repo.load()["memories"] == []

