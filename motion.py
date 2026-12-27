"""Local, dependency-free visual effects. Numerical methods stay untouched."""
from html import escape
from pathlib import Path

import streamlit as st
from catalog import CATALOG, GROUPS

ASSETS = Path(__file__).parent / "assets"

# Registered once per Python module. The supported component API runs our local
# JavaScript directly; untrusted equations and messages are never executable code.
_motion = st.components.v2.component(
    "instrument_desk_motion",
    js=(ASSETS / "motion.js").read_text(encoding="utf-8"),
    isolate_styles=False,
)


def install_motion():
    st.html("<style>" + (ASSETS / "motion.css").read_text(encoding="utf-8") + "</style>")
    with st.container(key="motion_bootstrap"):
        _motion(key="desk_motion_boot")


def render_motion_hero(method_id):
    title = escape(CATALOG[method_id]["title"])
    st.html(f'''<section class="fx-hero" aria-label="Instrument Desk introduction">
      <div class="fx-hero-copy"><div class="fx-eyebrow"><i></i> NUMERICAL COMPUTING, REIMAGINED</div>
      <h2>Precision in every step.<br><span>Possibility in every dimension.</span></h2>
      <p>Explore. Calculate. See the mathematics come alive.</p>
      <div class="fx-hero-meta"><span>36 METHODS</span><b> / </b><span>ONE WORKSPACE</span></div></div>
      <div class="fx-visual"><canvas id="desk-hero-canvas" aria-hidden="true"></canvas>
      <span class="fx-coordinate">x · y · z / LIVE GEOMETRY</span>
      <div class="fx-scene-label"><i></i><span>{title}</span></div></div>
      <span class="fx-corner fx-corner-tl"></span><span class="fx-corner fx-corner-br"></span>
    </section>''')


def sync_motion(method_id, view):
    item = CATALOG[method_id]
    payload = {"method": method_id, "title": item["title"],
               "group": GROUPS.index(item["group"]), "index": list(CATALOG).index(method_id), "view": view}
    with st.container(key="motion_sync"):
        _motion(data=payload, key="desk_motion_state")
