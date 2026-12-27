"""The in-app manual and the optional Ask Desk panel."""
from pathlib import Path
import json
import time
import streamlit as st
from appearance import icon
from catalog import CATALOG
from ai_client import PROVIDERS, AIUnavailable, provider_settings, build_messages, ask_ai
from help_content import (QUICK_START, EXPRESSION_GUIDE, READ_RESULTS, METHOD_CHOOSER,
                          build_context, input_guide, method_steps, offline_answer, brief_result)


def load_example(method_id, overrides=None):
    """Button callback: change widget values before Streamlit redraws the page."""
    item = CATALOG[method_id]
    st.session_state["method_group"] = item["group"]
    st.session_state[f"method_{item['group']}"] = method_id
    st.session_state["navigation"] = "Workbench"
    for field in item["fields"]:
        st.session_state[f"input_{method_id}_{field['name']}"] = (overrides or {}).get(field["name"], field["default"])
    st.session_state.pop(f"run_{method_id}", None)


def read_ai_settings(provider):
    try:
        secrets = st.secrets.to_dict()
    except (FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        secrets = {}
    except st.errors.StreamlitAPIException:
        raise AIUnavailable("The secrets file could not be read. Check its TOML format, then restart the app.") from None
    return provider_settings(provider, secrets)


def clear_chat(history_key):
    st.session_state[history_key] = []


@st.fragment
def render_assistant(method_id, state):
    """Chat events rerun this panel only, leaving unsubmitted form edits alone."""
    history_key = "desk_history_" + method_id
    with st.container(key="ask_desk_panel"):
        heading, settings = st.columns([1.8, 1], gap="small", vertical_alignment="center")
        with heading:
            st.html(f'<div class="helper-heading">{icon("sparkles", 28)}Ask Desk</div>')
        with settings, st.container(key="assistant_settings"):
            mode = st.session_state.get("ask_provider", "Built-in help")
            with st.popover("Built-in help" if mode == "Built-in help" else "AI Assistant", help="Assistant settings"):
                st.markdown("**Your desk companion**")
                provider = st.selectbox("Help mode", ["Built-in help", *PROVIDERS], key="ask_provider")
                key, model, setup_notice = "", "", ""
                if provider == "Built-in help":
                    st.caption("Built-in answers work offline, without an API key.")
                else:
                    try:
                        key, model = read_ai_settings(provider)
                    except AIUnavailable as exc:
                        setup_notice = str(exc)
                    st.caption(f"Model: {model}" if model else "Check the AI configuration.")
                    if not key:
                        st.info(setup_notice or "No API key configured. Built-in help is available. Open How to use → Connect AI.")
                    st.caption("Sending a question shares it, recent chat, and this worksheet's last inputs/result with the selected provider. API usage may use your credits.")
                st.button("Help with error", key="help_error_" + method_id, on_click=lambda: st.session_state.update(desk_pending_question="Help with the error or iteration limit."))
                st.button("Clear conversation", key="help_clear_" + method_id,
                          on_click=clear_chat, args=(history_key,))
                st.caption("After editing inputs, press Calculate first. Help never changes the numerical answer.")
        st.html('<p class="helper-subtitle">Your numerical computing companion.</p>')
        token_key = "desk_context_" + method_id
        token = provider + json.dumps(build_context(method_id, state), sort_keys=True, ensure_ascii=False)
        if st.session_state.get(token_key) != token:
            st.session_state[history_key] = []
            st.session_state[token_key] = token
        history = st.session_state[history_key]
        chosen = st.session_state.pop("desk_pending_question", None)
        with st.container(key="assistant_quick_actions"):
            left, right = st.columns(2, gap="small")
            if left.button("Explain result", icon=":material/menu_book:", key="help_result_" + method_id, width="stretch"):
                chosen = "Explain my result."
            if right.button("How to use", icon=":material/play_circle:", key="help_steps_" + method_id, width="stretch"):
                chosen = "How do I use this method?"
            if left.button("Input help", icon=":material/tune:", key="help_inputs_" + method_id, width="stretch"):
                chosen = "What do these inputs mean?"
            if right.button("Method details", icon=":material/calculate:", key="help_details_" + method_id, width="stretch"):
                chosen = "Method details"
        with st.container(key="result_explanation"):
            with st.expander("What does the result mean?", icon=":material/lightbulb:", expanded=True):
                st.markdown(brief_result(method_id, state))
        st.html(f'<div class="try-heading">{icon("chat", 20)}Try asking…</div>')
        with st.container(key="suggested_questions", horizontal=True, gap="small"):
            if st.button("Why did it converge?", key="ask_converge_" + method_id):
                chosen = "Why did it converge?"
            if st.button("How is the error bounded?", key="ask_bound_" + method_id):
                chosen = "How is the error bounded?"
            if st.button("Can I use a different interval?", key="ask_interval_" + method_id):
                chosen = "Can I use a different interval?"
        messages_box = st.empty()
        with st.container(key="ask_composer"):
            typed = st.chat_input("Ask a question about this calculation…", key="desk_question_" + method_id, max_chars=1600)
        question = (typed or chosen or "").strip()
        if question:
            source, notice, answer = "Built-in help", "", None
            if provider != "Built-in help":
                try:
                    if not key:
                        raise AIUnavailable(setup_notice or "No API key is configured; using the built-in guide.")
                    now = time.monotonic()
                    recent = [t for t in st.session_state.get("desk_request_times", []) if now - t < 3600]
                    if recent and now - recent[-1] < 5:
                        raise AIUnavailable("Please wait a few seconds before another AI request.")
                    if len(recent) >= 30:
                        raise AIUnavailable("This browser session reached its 30-request hourly limit. Built-in help is still available.")
                    st.session_state["desk_request_times"] = recent + [now]
                    with messages_box, st.spinner("Asking " + provider + "…"):
                        answer = ask_ai(provider, key, model, build_messages(question, method_id, state, history))
                    source = provider
                except AIUnavailable as exc:
                    notice = str(exc)
            if answer is None:
                answer = offline_answer(question, method_id, state)
            history.extend([{"role": "user", "content": question},
                            {"role": "assistant", "content": answer, "source": source, "notice": notice}])
            st.session_state[history_key] = history[-8:]
            history = st.session_state[history_key]
        if history:
            with messages_box.container(), st.container(height=230, border=False, key="assistant_messages"):
                for message in history:
                    with st.chat_message(message["role"], avatar=":material/calculate:" if message["role"] == "assistant" else None):
                        if message["role"] == "assistant":
                            st.caption(message["source"])
                            if message.get("notice"):
                                st.info(message["notice"])
                        st.markdown(message["content"])


def render_manual(method_id):
    start, walkthrough, results, connect = st.tabs(["Start here", "Method walkthrough", "Reading results", "Connect AI"])
    with start:
        left, right = st.columns([1, 1.1], gap="large")
        with left:
            st.markdown("### Your first calculation")
            st.markdown(QUICK_START)
            st.info("Examples run automatically when you first open a method. After changing an input, press Calculate to update the result.")
            with st.expander("Which method should I choose?"):
                st.markdown(METHOD_CHOOSER)
        with right, st.container(border=True):
            st.markdown("### Try it: find √2")
            st.write("Solve x² − 2 = 0 using Bisection.")
            st.markdown("1. Enter **Function f(x):** `x^2 - 2`\n2. Set **Lower bound a = 1**, **Upper bound b = 2**.\n3. Keep **Tolerance = 1e-6**, **Iteration limit = 100**.\n4. Press **Calculate Root**. Expect a root near **1.41421356**.\n5. Open **Working Table / Iterations** to follow the interval shrinking.")
            st.button("Open this example ↗", key="tutorial_sqrt2", type="primary", on_click=load_example,
                      args=("bisection", {"f": "x^2 - 2"}))
            st.caption("Opens the Workbench and replaces Bisection's current inputs with this example.")
        with st.expander("How to type equations, vectors and matrices"):
            st.markdown(EXPRESSION_GUIDE)
        with st.expander("How to compare four root methods"):
            st.markdown(offline_answer("compare", method_id, {}))
    with walkthrough:
        selected = st.selectbox("Choose a walkthrough", list(CATALOG), index=list(CATALOG).index(method_id),
                                format_func=lambda k: CATALOG[k]["title"], key="guide_method")
        st.markdown(method_steps(selected))
        st.latex(CATALOG[selected]["formula"])
        st.dataframe(input_guide(selected), hide_index=True, width="stretch")
        st.button("Load this method's example ↗", key="guide_load", type="primary", on_click=load_example, args=(selected,))
        st.caption("Replaces this method's saved inputs with its built-in example and opens the Workbench.")
    with results:
        st.markdown(READ_RESULTS)
        st.markdown("### If something goes wrong")
        st.markdown("- **Opposite signs:** check f(a) and f(b), and continuity on the interval.\n- **Simpson subintervals:** use even n for 1/3; a multiple of 3 for 3/8.\n- **Undefined expression:** check syntax, square roots, logarithms and division by zero.\n- **Matrix errors:** check dimensions, nonsingularity and the method's extra assumptions.\n- **Limit reached:** check convergence conditions and starting inputs before raising the limit.")
        st.write("Open Ask Desk beside your worksheet and open the help-mode badge and choose Help with error for guidance on its recorded error.")
    with connect:
        st.markdown((Path(__file__).parent / "AI_SETUP.md").read_text())
