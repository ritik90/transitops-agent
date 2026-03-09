import requests
import streamlit as st
import os


API_URL = os.getenv("TRANSITOPS_API_URL", "http://localhost:8000/chat")


st.set_page_config(page_title="TransitOps Agent", page_icon="🚌", layout="wide")

st.title("🚌 TransitOps Agent")
st.caption("Agentic AI transit copilot with planning, disruptions, memory, and semantic recall.")

if "session_id" not in st.session_state:
    st.session_state.session_id = "streamlit_demo"

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Settings")
    st.session_state.session_id = st.text_input("Session ID", value=st.session_state.session_id)
    include_debug = st.checkbox("Include debug", value=False)

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("debug"):
            with st.expander("Debug"):
                st.json(msg["debug"])

user_input = st.chat_input("Ask about routes, delays, or preferences...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    payload = {
        "message": user_input,
        "session_id": st.session_state.session_id,
        "include_debug": include_debug,
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()

        assistant_msg = {
            "role": "assistant",
            "content": data.get("answer", "No answer returned."),
            "debug": {
                "task_type": data.get("task_type"),
                "profile": data.get("profile"),
                "trace": data.get("trace"),
                "debug": data.get("debug"),
                "errors": data.get("errors"),
            } if include_debug else None,
        }

    except Exception as e:
        assistant_msg = {
            "role": "assistant",
            "content": f"Error contacting backend: {e}",
            "debug": None,
        }

    st.session_state.messages.append(assistant_msg)
    st.rerun()