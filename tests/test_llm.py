from pathlib import Path

import httpx
import pytest

from app import llm


@pytest.fixture(autouse=True)
def isolated_agent(monkeypatch, tmp_path):
    for name in (
        "DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN",
        "OPENAI_API_KEY", "BR_API_MODEL",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    llm.set_agent(None)
    yield
    llm.set_agent(None)


def test_desktop_command_and_cache(monkeypatch, tmp_path):
    monkeypatch.delenv("BR_MOCK")
    monkeypatch.setenv("CODEX_BIN", "test-codex")
    llm.set_agent("desktop")
    image = tmp_path / "shot.png"
    image.write_bytes(b"image")
    calls = []

    def run(command, **kwargs):
        calls.append(command)
        assert command[:5] == ["test-codex", "exec", "-s", "read-only", "--skip-git-repo-check"]
        assert "model_reasoning_effort=low" in command
        assert command[-2:] == ["-i", str(image)]
        assert kwargs["input"] == "Describe the image."
        assert kwargs["encoding"] == "utf-8"
        assert kwargs["timeout"] == 180
        Path(command[command.index("-o") + 1]).write_text("A screenshot.", encoding="utf-8")

    monkeypatch.setattr(llm.subprocess, "run", run)
    assert llm.ask("Describe the image.", [image]) == "A screenshot."
    assert llm.ask("Describe the image.", [image]) == "A screenshot."
    assert len(calls) == 1


def test_api_request_and_response(monkeypatch, tmp_path):
    monkeypatch.delenv("BR_MOCK")
    monkeypatch.setenv("OPENAI_API_KEY", "env-key")
    monkeypatch.setenv("BR_API_MODEL", "env-model")
    llm.set_agent("api", "page-key", "page-model")
    image = tmp_path / "shot.png"
    image.write_bytes(b"PNG")

    def post(url, *, headers, json, timeout):
        assert url == "https://api.openai.com/v1/responses"
        assert headers == {"Authorization": "Bearer page-key"}
        assert timeout == 180
        assert json == {
            "model": "page-model",
            "input": [{
                "role": "user",
                "content": [
                    {"type": "input_text", "text": "Describe the image."},
                    {"type": "input_image", "image_url": "data:image/png;base64,UE5H"},
                ],
            }],
        }
        return httpx.Response(200, json={"output": [
            {"type": "reasoning"},
            {"type": "message", "content": [
                {"type": "output_text", "text": "One"},
                {"type": "refusal", "refusal": "Ignored"},
                {"type": "output_text", "text": " two"},
            ]},
            {"type": "message", "content": [{"type": "output_text", "text": "."}]},
        ]})

    monkeypatch.setattr(llm.httpx, "post", post)
    assert llm.ask("Describe the image.", [image]) == "One two."


def test_mock_check(monkeypatch):
    def unexpected_call(*args, **kwargs):
        pytest.fail("Mock mode tried to contact the API.")

    monkeypatch.setattr(llm.httpx, "post", unexpected_call)
    llm.set_agent("api")
    assert llm.is_mock()
    assert llm.check() is None
    with pytest.raises(RuntimeError, match="mock agent"):
        llm.ask("Do nothing.")
