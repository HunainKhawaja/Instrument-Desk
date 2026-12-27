"""Exercise the real Streamlit app without launching a separate browser."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
from catalog import CATALOG, GROUPS

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_every_method_view_and_library():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    for group in GROUPS:
        app.selectbox(key="method_group").set_value(group).run()
        for key, item in CATALOG.items():
            if item["group"] == group:
                app.radio(key="method_" + group).set_value(key).run()
                assert not app.exception, key
                assert not app.error, key
    app.radio(key="navigation").set_value("Method library").run()
    app.text_input[0].set_value("Simpson").run()
    assert not app.exception
    assert [entry.label for entry in app.expander] == ["04 / Numerical integration"]


def test_custom_equation_validation_and_reset():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.text_input(key="input_bisection_f").set_value("x^2 - 2")
    app.button(key="calculate_bisection").click().run()
    assert not app.exception
    assert abs(app.session_state["run_bisection"]["output"]["value"] - 2**0.5) < 1e-6
    app.radio(key="method_01 / Root finding").set_value("secant").run()
    app.radio(key="method_01 / Root finding").set_value("bisection").run()
    assert app.text_input(key="input_bisection_f").value == "x^2 - 2"
    app.text_input(key="input_bisection_f").set_value("x^2 + 1")
    app.button(key="calculate_bisection").click().run()
    assert len(app.error) == 1
    assert "opposite signs" in app.error[0].value
    assert not app.exception
    app.button(key="reset_bisection").click().run()
    assert not app.exception
    assert not app.error
    assert app.text_input(key="input_bisection_f").value == "x^3 - x - 2"
    assert app.session_state["run_bisection"]["output"]["converged"]


def test_comparison_and_invalid_rearrangement():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.radio(key="navigation").set_value("Compare methods").run()
    app.button(key="compare_submit").click().run()
    assert not app.exception
    comparison = app.session_state["comparison"]
    assert len(comparison["rows"]) == 4
    assert all(row["Status"] == "Converged" for row in comparison["rows"])
    app.text_input[2].set_value("0")
    app.button(key="compare_submit").click().run()
    assert app.session_state["comparison"]["rows"][3]["Status"] == "Does not satisfy the original f(x)"


def test_manual_opens_examples_and_method_walkthroughs():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.radio(key="navigation").set_value("How to use").run()
    assert not app.exception
    app.button(key="tutorial_sqrt2").click().run()
    assert not app.exception
    assert app.radio(key="navigation").value == "Workbench"
    assert app.text_input(key="input_bisection_f").value == "x^2 - 2"
    assert abs(app.session_state["run_bisection"]["output"]["value"] - 2**0.5) < 1e-6
    app.radio(key="navigation").set_value("How to use").run()
    app.selectbox(key="guide_method").set_value("runge_kutta_4").run()
    app.button(key="guide_load").click().run()
    assert not app.exception
    assert app.selectbox(key="method_group").value == CATALOG["runge_kutta_4"]["group"]
    assert app.text_input(key="input_runge_kutta_4_f").value == "x + y"
    assert app.session_state["run_runge_kutta_4"]["output"]["converged"]


def test_builtin_chat_result_error_fresh_context_and_clear():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.button(key="help_result_bisection").click().run()
    assert not app.exception
    messages = app.session_state["desk_history_bisection"]
    assert len(messages) == 2 and messages[-1]["source"] == "Built-in help"
    assert "1.52138" in messages[-1]["content"]
    app.run()
    assert len(app.session_state["desk_history_bisection"]) == 2
    app.text_input(key="input_bisection_f").set_value("x^2 + 1")
    app.button(key="calculate_bisection").click().run()
    assert app.session_state["desk_history_bisection"] == []
    app.button(key="help_error_bisection").click().run()
    assert not app.exception
    assert "opposite signs" in app.session_state["desk_history_bisection"][-1]["content"]
    app.button(key="help_clear_bisection").click().run()
    assert not app.exception
    assert app.session_state["desk_history_bisection"] == []


def test_missing_key_is_an_explicit_local_fallback(monkeypatch):
    import desk_help
    monkeypatch.setattr(desk_help, "read_ai_settings", lambda provider: ("", "test-model"))
    monkeypatch.setattr(desk_help, "ask_ai", lambda *args: (_ for _ in ()).throw(AssertionError("Unexpected network request")))
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.selectbox(key="ask_provider").set_value("DeepSeek").run()
    app.chat_input(key="desk_question_bisection").set_value("How do I use this?").run()
    assert not app.exception
    answer = app.session_state["desk_history_bisection"][-1]
    assert answer["source"] == "Built-in help"
    assert "No API key" in answer["notice"]
    assert "Calculate" in answer["content"]


def test_cloud_chat_uses_current_worksheet_without_repeat_requests(monkeypatch):
    import desk_help
    calls = []
    monkeypatch.setattr(desk_help, "read_ai_settings", lambda provider: ("test-only-key", "test-model"))

    def fake_ai(provider, key, model, messages):
        calls.append(messages)
        return "This is your recorded Bisection result."

    monkeypatch.setattr(desk_help, "ask_ai", fake_ai)
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.selectbox(key="ask_provider").set_value("Groq").run()
    app.chat_input(key="desk_question_bisection").set_value("Explain my result").run()
    assert not app.exception
    assert app.session_state["desk_history_bisection"][-1]["source"] == "Groq"
    assert len(calls) == 1 and "x^3 - x - 2" in calls[0][0]["content"]
    app.run()
    assert len(calls) == 1
    app.chat_input(key="desk_question_bisection").set_value("Explain the inputs").run()
    assert len(calls) == 1
    assert "few seconds" in app.session_state["desk_history_bisection"][-1]["notice"]
