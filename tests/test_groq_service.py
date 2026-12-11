from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from services.groq_service import GroqServiceError, chat_completion


def test_model_not_found_is_reported_as_configuration_error(monkeypatch):
    class ModelNotFoundError(Exception):
        status_code = 404

    completions = Mock()
    completions.create.side_effect = ModelNotFoundError()
    client = SimpleNamespace(
        chat=SimpleNamespace(completions=completions)
    )
    monkeypatch.setattr("groq.Groq", lambda api_key: client)

    with pytest.raises(GroqServiceError, match="configured Groq model is not available"):
        chat_completion("test-key", "unknown-model", "system", "{}", "hello")
