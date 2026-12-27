"""Small presentation helpers. All calculations stay in methods/."""
import base64
from html import escape
from pathlib import Path
import streamlit as st
from catalog import CATALOG

ICONS = {
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "layers": '<path d="m3 8 9-5 9 5-9 5-9-5Zm0 5 9 5 9-5M3 18l9 5 9-5"/>',
    "sliders": '<path d="M3 6h8m4 0h6M3 17h3m4 0h11"/><circle cx="13" cy="6" r="2"/><circle cx="8" cy="17" r="2"/>',
    "book": '<path d="M12 5C8 2 4 3 2 4v16c4-2 7-1 10 1 3-2 6-3 10-1V4c-3-1-6-2-10 1Zm0 0v16"/>',
    "sparkles": '<path d="m12 5 2.2 6.8L21 14l-6.8 2.2L12 23l-2.2-6.8L3 14l6.8-2.2L12 5ZM4 1l.9 2.1L7 4l-2.1.9L4 7l-.9-2.1L1 4l2.1-.9L4 1Zm15 0 1.1 2.9L23 5l-2.9 1.1L19 9l-1.1-2.9L15 5l2.9-1.1L19 1Z"/>',
    "sigma": '<path d="M18 4H6l7 8-7 8h12"/>',
    "bounds": '<path d="M7 4H3v16h4M17 4h4v16h-4"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="m7 12 3 3 7-7"/>',
    "home": '<path d="m3 10 9-8 9 8M5 8v13h5v-7h4v7h5V8"/>',
    "chat": '<path d="M21 11c0 5-4 8-9 8H8l-6 3 2-6C-2 4 17-3 21 8Z"/>',
}


def icon(name, size=20):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#d2581b" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    source = base64.b64encode(svg.encode()).decode()
    return f'<img class="desk-icon" src="data:image/svg+xml;base64,{source}" width="{size}" height="{size}" alt="">'


def apply_theme():
    root = Path(__file__).parent
    css = (root / "styles.css").read_text()
    for token, filename in [("WAVE_DARK", "wave-dark.svg"), ("WAVE_LIGHT", "wave-light.svg")]:
        data = base64.b64encode((root / "assets" / filename).read_bytes()).decode()
        css = css.replace(token, "data:image/svg+xml;base64," + data)
    st.html("<style>" + css + "</style>")


def set_view(view):
    st.session_state["navigation"] = view


def select_method(method_id):
    group = CATALOG[method_id]["group"]
    st.session_state["method_group"] = group
    st.session_state[f"method_{group}"] = method_id
    set_view("Workbench")


@st.dialog("Search your desk")
def search_desk():
    query = st.text_input("Find a method or example", placeholder="Try Bisection, Simpson, or matrix…", key="desk_search_query")
    matches = [(key, item) for key, item in CATALOG.items()
               if query.lower() in (item["title"] + " " + item["group"] + " example").lower()]
    st.caption(f"{len(matches)} matching methods")
    for key, item in matches[:8]:
        if st.button(item["title"] + " · " + item["group"].split(" / ")[-1], key="search_" + key,
                     on_click=select_method, args=(key,), width="stretch"):
            st.rerun()
    st.divider()
    for view in ["How to use", "Method library", "Compare methods"]:
        if st.button(view, key="search_page_" + view, on_click=set_view, args=(view,), width="stretch"):
            st.rerun()


def top_bar(method_id):
    with st.container(key="topbar"):
        title, search, status, profile = st.columns([1.75, 1.05, .13, .18], gap="small", vertical_alignment="center")
        with title:
            st.html('<h1 class="hero-title">Make every <em>iteration</em> count.</h1><p class="hero-subtitle">A modern numerical computing workspace for precise, reliable results.</p>')
        with search:
            if st.button("Search methods, docs, or examples…", icon=":material/search:", key="open_search", width="stretch", shortcut="Ctrl+K"):
                search_desk()
        with status:
            with st.popover(":material/notifications:", key="notifications", help="Calculation status"):
                st.markdown("**Desk status**")
                state = st.session_state.get("run_" + method_id, {})
                if "error" in state:
                    st.write("The last calculation needs your attention: " + state["error"])
                elif state.get("output", {}).get("converged") is False:
                    st.write(state["output"]["note"])
                else:
                    st.write("Your desk is ready. Results and conversations stay in this browser session until you refresh or close it.")
        with profile:
            with st.popover("HK", key="workspace_profile", help="Your workspace"):
                st.markdown("**Hunain’s workspace**")
                st.caption("Instrument Desk · Numerical Computing")
                st.button("Open user manual", key="profile_guide", on_click=set_view, args=("How to use",))


def workspace_header(method_id):
    item = CATALOG[method_id]
    view = st.session_state.get("navigation", "Workbench")
    group = item["group"].split(" / ")[-1].title()
    title = "Bisection Method" if method_id == "bisection" else item["title"]
    subtitle = "Find a root of f(x) = 0 by repeatedly halving an interval that contains a sign change." if method_id == "bisection" else item["explanation"]
    if view != "Workbench":
        title, subtitle = {
            "Compare methods": ("Compare Methods", "One equation. Four approaches. Follow their convergence side by side."),
            "Method library": ("Method Library", "Explore the ideas, assumptions, and formulas behind all 36 methods."),
            "How to use": ("How to Use Your Desk", "From your first equation to understanding every step of the result."),
        }[view]
    with st.container(key="workspace_header"):
        st.html(f'<div class="breadcrumb">{icon("home", 18)}<span>/</span><span>{escape(item["group"].replace(" / ", "  ").title())}</span><span>/</span><b>{escape(title)}</b></div>')
        heading, navigation = st.columns([1.25, 1.25], gap="small", vertical_alignment="center")
        with heading:
            st.html(f'<div class="method-heading"><div class="method-symbol">{icon("target", 26)}</div><div><div class="title-line"><h2>{escape(title)}</h2><span class="method-badge">{escape(group)}</span></div><p>{escape(subtitle)}</p></div></div>')
        with navigation:
            icons = {"Workbench": "deployed_code", "Compare methods": "bar_chart", "Method library": "menu_book", "How to use": "play_circle"}
            return st.radio("View", list(icons), format_func=lambda value: f":material/{icons[value]}: {value}",
                            horizontal=True, key="navigation", label_visibility="collapsed", width="stretch")
