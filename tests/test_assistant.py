"""The assistant uses actual worksheet data and fails safely without a service."""
import json
from unittest.mock import Mock
import numpy as np
import pytest
import requests
from catalog import CATALOG
from help_content import input_guide, build_context, offline_answer
from ai_client import PROVIDERS, AIUnavailable, provider_settings, build_messages, ask_ai


def sample_state():
    return {"inputs": {"f": "x^2 - 2", "a": 1, "b": 2, "tolerance": 1e-6, "max_iterations": 100},
            "output": {"value": np.float64(1.41421356), "converged": True,
                       "metrics": {"Residual |f(x)|": 6.7e-9}, "note": "Stopped on residual.",
                       "rows": [{"Iteration": i, "x": 1.4} for i in range(1, 30)]}}


def test_all_method_guides_cover_their_actual_fields():
    for key, item in CATALOG.items():
        rows = input_guide(key)
        assert [row["Input"] for row in rows] == [f["label"] for f in item["fields"]]
        assert all(row["Meaning"] and row["Example"] for row in rows)


def test_context_uses_last_calculation_and_excludes_unrelated_state():
    state = sample_state()
    state["api_key"] = "never-send-this"
    state["inputs"]["password"] = "never-send-this"
    state["output"]["private"] = "never-send-this"
    context = build_context("bisection", state)
    serialized = json.dumps(context, allow_nan=False)
    assert "never-send-this" not in serialized
    assert context["last_inputs"]["f"] == "x^2 - 2"
    assert context["result"]["value"] == 1.41421356
    assert len(context["result"]["last_working_rows"]) == 5
    assert context["result"]["recorded_rows"] == 29
    assert "Unsubmitted edits" in context["context_note"]


def test_large_arrays_and_infinite_metrics_are_serializable_and_labelled():
    state = sample_state()
    state["output"]["value"] = np.ones((20, 20))
    state["output"]["metrics"] = {"Condition number": np.inf}
    context = build_context("conditioning", state)
    text = json.dumps(context, allow_nan=False)
    assert "more entries omitted" in text
    assert context["result"]["metrics"]["Condition number"] == "inf"


def test_local_help_explains_actual_result_and_recorded_error():
    state = sample_state()
    answer = offline_answer("Explain my result", "bisection", state)
    assert "1.41421356" in answer
    assert "true solution error" in answer
    state = {"inputs": state["inputs"], "error": "Bisection needs opposite signs at the two endpoints."}
    answer = offline_answer("Help with the error", "bisection", state)
    assert "continuous" in answer and "a=1" in answer
    assert "separate worked example" in answer
    assert "no roots" in answer


@pytest.mark.parametrize("method,error,expected", [
    ("simpson_one_third", "Simpson's 1/3 rule needs an even number of subintervals.", "positive even"),
    ("simpson_three_eighths", "Simpson's 3/8 rule needs a multiple of 3 subintervals.", "multiple of 3"),
    ("cholesky", "The matrix is not positive definite.", "Gaussian Elimination"),
])
def test_method_specific_fixes(method, error, expected):
    assert expected in offline_answer("Why the error?", method, {"error": error})


def test_provider_settings_are_explicit_and_environment_takes_precedence():
    assert provider_settings("DeepSeek", {"DEEPSEEK_API_KEY": "file-key"}, {"DEEPSEEK_API_KEY": "env-key"})[0] == "env-key"
    assert provider_settings("Groq", {"GROQ_API_KEY": "paste-your-key-here"}, {})[0] == ""
    assert provider_settings("Grok (xAI)", {}, {}) == ("", "grok-4.7")


def test_messages_bound_history_and_reject_oversized_questions():
    history = [{"role": "user", "content": "x" * 8000} for _ in range(40)]
    messages = build_messages("Explain this", "bisection", sample_state(), history)
    assert len(messages) == 8
    assert all(len(m["content"]) == 4000 for m in messages[1:-1])
    assert "x^2 - 2" in messages[0]["content"]
    assert "1.41421356" in messages[0]["content"]
    with pytest.raises(AIUnavailable):
        build_messages("x" * 1601, "bisection", sample_state(), [])


@pytest.mark.parametrize("provider", list(PROVIDERS))
def test_request_authentication_endpoint_and_visible_response(provider):
    data = {"choices": [{"message": {"content": "Use Calculate."}, "finish_reason": "stop"}]}
    if provider == "Grok (xAI)":
        data = {"status": "completed", "output": [
            {"type": "reasoning", "summary": []},
            {"type": "message", "content": [{"type": "output_text", "text": "Use Calculate."}]}]}
    transport = Mock(return_value=Mock(status_code=200, json=lambda: data))
    messages = build_messages("Help", "bisection", sample_state(), [])
    answer = ask_ai(provider, "private-test-key", PROVIDERS[provider]["model"], messages, post=transport)
    assert answer == "Use Calculate."
    args, kwargs = transport.call_args
    assert args[0] == PROVIDERS[provider]["url"]
    assert kwargs["headers"]["Authorization"] == "Bearer private-test-key"
    assert "private-test-key" not in json.dumps(kwargs["json"])
    assert kwargs["timeout"] == (8, 40) and kwargs["allow_redirects"] is False
    if provider == "Grok (xAI)":
        assert kwargs["json"]["store"] is False
        assert kwargs["json"]["input"] == messages
    if provider == "DeepSeek":
        assert kwargs["json"]["thinking"]["type"] == "disabled"


def test_missing_key_never_sends_a_network_request():
    transport = Mock()
    with pytest.raises(AIUnavailable, match="No API key"):
        ask_ai("Groq", "", "model", [], post=transport)
    transport.assert_not_called()


@pytest.mark.parametrize("status,expected", [(400, "model"), (401, "API key"), (402, "credit"),
    (403, "access"), (404, "unavailable"), (429, "limit"), (503, "unsuccessful")])
def test_http_failures_have_safe_actionable_messages(status, expected):
    transport = Mock(return_value=Mock(status_code=status, text="do-not-display-private-body"))
    with pytest.raises(AIUnavailable, match=expected) as error:
        ask_ai("Groq", "key", "model", [], post=transport)
    assert "private-body" not in str(error.value)
    transport.assert_called_once()


@pytest.mark.parametrize("failure,expected", [(requests.Timeout("private"), "timed out"),
    (requests.ConnectionError("private"), "could not be reached")])
def test_network_failure_is_not_retried(failure, expected):
    transport = Mock(side_effect=failure)
    with pytest.raises(AIUnavailable, match=expected):
        ask_ai("Groq", "key", "model", [], post=transport)
    transport.assert_called_once()


@pytest.mark.parametrize("data", [{}, {"choices": []}, {"choices": [{"message": {"content": None}}]}, None])
def test_bad_provider_data_becomes_a_fallback(data):
    transport = Mock(return_value=Mock(status_code=200, json=lambda: data))
    with pytest.raises(AIUnavailable, match="no usable answer"):
        ask_ai("Groq", "key", "model", [], post=transport)


def test_response_limit_is_disclosed_and_key_cannot_be_echoed():
    data = {"choices": [{"message": {"content": "secret-example"}, "finish_reason": "length"}]}
    transport = Mock(return_value=Mock(status_code=200, json=lambda: data))
    answer = ask_ai("Groq", "secret-example", "model", [], post=transport)
    assert "secret-example" not in answer
    assert "response limit" in answer
