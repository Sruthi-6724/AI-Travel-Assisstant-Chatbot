import uuid

import folium
import streamlit as st
from streamlit_folium import st_folium

from agent.guards import check_message, check_rate_limit
from agent.loop import run_agent
from auth import require_login
from config import APP_NAME, GLOBAL_LIMIT, MAX_INPUT_CHARS
from storage import delete_all, delete_chat, list_chats, load_chat, save_chat, storage_enabled
from style import CSS

st.set_page_config(page_title=f"{APP_NAME} travel assistant", page_icon="🧭", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)

STAMPS = {"get_weather": ("Weather", "teal"),
          "get_place_info": ("Place info", "pink"),
          "calculate_budget": ("Budget", "gold"),
          "search_hotels": ("Hotels", "ink"),
          "split_expenses": ("Split", "teal"),
          "create_booking": ("Booking", "pink"),
          "find_nearby": ("Nearby", "gold")}
PIN_COLORS = {"food": "orange", "attractions": "green", "stay": "blue"}
QUICK_STARTS = [("Hampi weather", "What's the weather like in Hampi this week?"),
                ("Budget for 4", "What would a 3-day standard trip to Goa cost for 4 people?"),
                ("Food in Jaipur", "Show me good places to eat near the centre of Jaipur.")]


# ---------- helpers ----------
def stamps_html(tools):
    out = ""
    for name in dict.fromkeys(tools):  # unique, keeps order
        label, color = STAMPS.get(name, (name, "gold"))
        out += f'<span class="stamp {color}">{label}</span>'
    return out


def render_map(points, key):
    lat = sum(p["lat"] for p in points) / len(points)
    lon = sum(p["lon"] for p in points) / len(points)
    fmap = folium.Map(location=[lat, lon], zoom_start=14, tiles="OpenStreetMap")
    for p in points:
        folium.Marker([p["lat"], p["lon"]], tooltip=p["name"], popup=p["name"],
                      icon=folium.Icon(color=PIN_COLORS.get(p.get("category"), "purple"))).add_to(fmap)
    fmap.fit_bounds([[p["lat"], p["lon"]] for p in points])
    st_folium(fmap, height=320, width=700, returned_objects=[], key=key)


def render(role, content, tools=None, points=None, key=""):
    with st.chat_message(role, avatar="🧭" if role == "assistant" else "🙋"):
        marker = "a-marker" if role == "assistant" else "u-marker"
        st.markdown(f'<span class="{marker}"></span>', unsafe_allow_html=True)
        st.markdown(content)
        if points:
            render_map(points, key)
        if tools:
            st.markdown(stamps_html(tools), unsafe_allow_html=True)


def new_chat():
    st.session_state.history, st.session_state.display = [], []
    st.session_state.chat_id = uuid.uuid4().hex


def gate(prompt, uid):
    """Return an error message if the message should be blocked, else None."""
    ok, err = check_message(prompt)
    if not ok:
        return err
    ok, wait = check_rate_limit(uid)
    if not ok:
        return f"You've reached the message limit for now. Try again in about {wait // 60 + 1} minutes."
    ok, _ = check_rate_limit("global", limit=GLOBAL_LIMIT)
    if not ok:
        return "The demo is busy right now. Please try again in a few minutes."
    return None


# ---------- state ----------
for k, v in {"history": [], "display": [], "pending": None, "chat_id": uuid.uuid4().hex}.items():
    st.session_state.setdefault(k, v)

# ---------- hero ----------
st.markdown(f"""
<div class="hero">
  <div class="sun"></div><div class="sea"></div><div class="bloom"></div>
  <div class="hero-title">{APP_NAME}</div>
  <div class="hero-sub">Tell me where you want to go. I'll check the weather, find places on the map, and plan your days.</div>
</div>
""", unsafe_allow_html=True)

# ---------- login ----------
user = require_login()
uid, is_guest = user["uid"], user.get("guest", False)
can_save = storage_enabled() and not is_guest
if can_save and "chats" not in st.session_state:
    st.session_state.chats = list_chats(uid)

# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### Your trip desk")
    st.markdown("Guest mode: trips are not saved." if is_guest else f"Signed in as {user['email']}")
    if st.button("Start a new trip", use_container_width=True):
        new_chat()
        st.rerun()

    if can_save and st.session_state.get("chats"):
        st.markdown("**Saved trips**")
        for c in st.session_state.chats:
            col_open, col_del = st.columns([5, 1])
            if col_open.button(c["title"], key=f"open-{c['id']}", use_container_width=True):
                data = load_chat(uid, c["id"])
                if data:
                    st.session_state.update(history=data["history"], display=data["display"],
                                            chat_id=c["id"])
                    st.rerun()
            if col_del.button("✕", key=f"del-{c['id']}"):
                delete_chat(uid, c["id"])
                st.session_state.chats = list_chats(uid)
                if st.session_state.chat_id == c["id"]:
                    new_chat()
                st.rerun()
        with st.expander("Privacy"):
            sure = st.checkbox("Yes, delete everything")
            if st.button("Delete all my saved trips", disabled=not sure):
                delete_all(uid)
                st.session_state.chats = []
                new_chat()
                st.rerun()

    st.markdown("**I can help with**")
    st.markdown("Weather forecasts\n\nHistory of places\n\nNearby places on a map\n\n"
                "Budget estimates\n\nHotel suggestions\n\nTrip splitter\n\nDemo bookings")
    if st.button("Log out", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# ---------- input ----------
prompt = st.chat_input("Where to next?", max_chars=MAX_INPUT_CHARS)
if st.session_state.pending:
    prompt, st.session_state.pending = st.session_state.pending, None

if not st.session_state.display and not prompt:
    for col, (label, text) in zip(st.columns(3), QUICK_STARTS):
        if col.button(label, use_container_width=True):
            st.session_state.pending = text
            st.rerun()

# ---------- history ----------
for i, m in enumerate(st.session_state.display):
    render(m["role"], m["content"], m.get("tools"), m.get("points"), key=f"map-{i}")

# ---------- new message ----------
if prompt:
    problem = gate(prompt, uid)
    if problem:
        st.warning(problem)
    else:
        render("user", prompt)
        with st.chat_message("assistant", avatar="🧭"):
            st.markdown('<span class="a-marker"></span>', unsafe_allow_html=True)
            with st.spinner("Charting your route..."):
                reply, tools, new_history, points = run_agent(st.session_state.history, prompt)
            st.markdown(reply)
            n = len(st.session_state.display)
            if points:
                render_map(points, key=f"map-{n + 1}")
            if tools:
                st.markdown(stamps_html(tools), unsafe_allow_html=True)

        st.session_state.history = new_history
        st.session_state.display += [{"role": "user", "content": prompt},
                                     {"role": "assistant", "content": reply,
                                      "tools": tools, "points": points}]
        if can_save:
            title = st.session_state.display[0]["content"]
            save_chat(uid, st.session_state.chat_id, title,
                      st.session_state.display, st.session_state.history)
            st.session_state.chats = list_chats(uid)