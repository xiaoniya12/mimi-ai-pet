import json
from types import SimpleNamespace

from ai.chat import ChatService
from game.pet import PetState


class FakeCompletions:
    def __init__(self, payload=None, error=None):
        self.payload, self.error = payload, error

    def create(self, **kwargs):
        if self.error:
            raise self.error
        message = SimpleNamespace(content=json.dumps(self.payload, ensure_ascii=False))
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def fake_client(payload=None, error=None):
    return SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions(payload, error)))


def test_deepseek_structured_response_is_used():
    service = ChatService(client=fake_client({"mood": "happy", "intensity": 0.9, "reply": "真棒呀！"}))
    result = service.respond("我成功了", PetState(), [], [])
    assert result.mode == "deepseek" and result.reply == "真棒呀!".replace("!", "！")


def test_api_failure_is_explicit_and_falls_back():
    service = ChatService(client=fake_client(error=TimeoutError("timeout")))
    result = service.respond("我好累", PetState(), [], [])
    assert result.mode == "local" and "TimeoutError" in result.error and result.emotion.mood == "sleepy"


def test_without_key_is_local_mode_not_fake_api():
    result = ChatService(api_key="").respond("你好", PetState(), [], [])
    assert result.mode == "local" and result.error is None

