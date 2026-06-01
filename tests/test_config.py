import utils.config as config


def test_read_deployment_setting_prefers_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "env-key")

    assert config.read_deployment_setting("OPENAI_API_KEY") == "env-key"


def test_read_deployment_setting_returns_default_without_secret(monkeypatch):
    monkeypatch.delenv("MISSING_DEPLOYMENT_SETTING", raising=False)

    assert config.read_deployment_setting("MISSING_DEPLOYMENT_SETTING", "fallback") == "fallback"
