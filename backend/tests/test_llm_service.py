from app.services import llm_service


class DummyResponse:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self._data


def test_generate_answer_fallback_without_chunks():
    out = llm_service.generate_answer("Q", [])
    assert "could not find" in out.lower()


def test_generate_answer_success(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "MISTRAL_API_KEY", "test-key")

    def _fake_post(*args, **kwargs):
        payload = kwargs.get("json", {})
        assert payload.get("max_tokens") is not None
        return DummyResponse({"choices": [{"message": {"content": "Answer text"}}]})

    monkeypatch.setattr(llm_service.requests, "post", _fake_post)

    out = llm_service.generate_answer("Q", ["ctx"])
    assert out == "Answer text"


def test_generate_answer_network_fallback(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "MISTRAL_API_KEY", "test-key")

    def _raise(*args, **kwargs):
        raise RuntimeError("network")

    monkeypatch.setattr(llm_service.requests, "post", _raise)

    out = llm_service.generate_answer("Tell me projects", ["Implemented project alpha", "Built platform beta"])
    assert "project" in out.lower() or "built" in out.lower()


def test_generate_answer_what_is_fallback(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "MISTRAL_API_KEY", "test-key")

    def _raise(*args, **kwargs):
        raise RuntimeError("network")

    monkeypatch.setattr(llm_service.requests, "post", _raise)
    out = llm_service.generate_answer(
        "What is eSynapse?",
        ["eSynapse is an AI agent automation platform for legal and finance workflows."],
    )
    assert "automation platform" in out.lower()


def test_call_mistral_rejects_placeholder_key(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "MISTRAL_API_KEY", "replace_with_your_mistral_key")

    try:
        llm_service._call_mistral([{"role": "user", "content": "x"}])
        assert False, "Expected RuntimeError"
    except RuntimeError as exc:
        assert "MISTRAL_API_KEY" in str(exc)


def test_simple_fallback_answer_default_path():
    out = llm_service._simple_fallback_answer("random question", ["Some context sentence."])
    assert len(out) > 0


def test_summarize_text_fallback(monkeypatch):
    monkeypatch.setattr(llm_service.settings, "MISTRAL_API_KEY", None)
    out = llm_service.summarize_text("word " * 200)
    assert len(out) > 10
