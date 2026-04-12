from __future__ import annotations

from model_gateway.registry import load_providers


def test_empty_provider_config_falls_back_to_ollama(tmp_path):
    config_path = tmp_path / "providers.yml"
    config_path.write_text("providers: {}\n", encoding="utf-8")

    providers = load_providers(config_path)

    assert "ollama" in providers
