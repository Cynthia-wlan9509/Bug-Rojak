from app import store


def test_save_and_reset(monkeypatch, tmp_path):
    for name in ("DISCORD_BOT_TOKEN", "DISCORD_CHANNELS", "CODEX_BIN", "OPENAI_API_KEY", "BR_API_MODEL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BR_MOCK", "1")
    monkeypatch.setenv("BR_STATE", str(tmp_path))
    state = store.load()
    assert list(state.games) == ["sky", "forest"]
    state.cur = "forest"
    state.agent = "api"
    state.api_key = "secret"
    state.api_model = "example"
    state.accuracy = {"reports": 55}
    state.took = {"run": 4}
    state.took_for = "api:example"
    state.games["forest"].discord = True
    store.save(state)
    assert store.load() == state
    assert list(tmp_path.iterdir()) == [tmp_path / "state.json"]

    reset = store.reset()
    assert store.load() == reset
    assert reset.cur == "sky" and reset.agent is None
    assert not reset.games["forest"].discord
    for field in ("api_key", "api_model", "accuracy", "took", "took_for"):
        assert getattr(reset, field) == getattr(state, field)
