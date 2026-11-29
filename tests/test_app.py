from pathlib import Path
from tempfile import TemporaryDirectory

from streamlit.testing.v1 import AppTest


def test_adopt_interact_chat_and_memory_page(monkeypatch):
    Path("data").mkdir(exist_ok=True)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    with TemporaryDirectory(dir="data") as temp_dir:
        monkeypatch.setenv("MIMI_DATA_PATH", str(Path(temp_dir) / "ui_state.json"))
        app = AppTest.from_file("app.py", default_timeout=15).run()
        assert not app.exception
        app.text_input[0].set_value("团团")
        app.selectbox[0].select("活泼型")
        app.button[0].click().run()
        assert not app.exception
        assert any(button.label == "🫳 摸摸" for button in app.button)

        touch = next(button for button in app.button if button.label == "🫳 摸摸")
        touch.click().run()
        assert not app.exception

        message = next(field for field in app.text_input if field.label == "消息")
        message.set_value("我最近正在准备一个 AI 比赛。")
        send = next(button for button in app.button if button.label == "发送")
        send.click().run()
        assert not app.exception

        app.radio[0].set_value("记忆").run()
        assert not app.exception
        assert any("AI 比赛" in markdown.value for markdown in app.markdown)
