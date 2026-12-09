import json
import os
import uuid
from datetime import datetime
import streamlit as st

SESSIONS_FILE = "./sessions.json"


def load_all_sessions() -> dict:
    if os.path.exists(SESSIONS_FILE):
        try:
            with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_all_sessions(sessions: dict):
    try:
        with open(SESSIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(sessions, f, ensure_ascii=False, indent=2)
    except IOError:
        pass


def save_sessions():
    all_sessions = load_all_sessions()
    user_sessions = st.session_state.get("sessions", {})
    for sid, sess in user_sessions.items():
        all_sessions[sid] = sess
    save_all_sessions(all_sessions)


def get_current_user_info():
    user = st.session_state.get("user")
    if not user:
        return None, None
    return user.get("id"), user.get("role")


def get_user_sessions(user_id: str = None, role: str = None) -> dict:
    all_sessions = load_all_sessions()
    if user_id is None or role is None:
        user_id, role = get_current_user_info()
    if not user_id:
        return {}
    return {
        sid: sess
        for sid, sess in all_sessions.items()
        if sess.get("user_id") == user_id and sess.get("role") == role
    }


def init_session_state():
    user_id, role = get_current_user_info()
    if not user_id:
        st.session_state.sessions = {}
        st.session_state.current_session = None
        return

    user_sessions = get_user_sessions(user_id, role)
    st.session_state.sessions = user_sessions

    if "current_session" not in st.session_state or st.session_state.current_session is None:
        if user_sessions:
            latest_id = max(
                user_sessions.keys(),
                key=lambda sid: user_sessions[sid].get("created_at", ""),
            )
            st.session_state.current_session = latest_id
        else:
            st.session_state.current_session = None

    if "memories" not in st.session_state:
        st.session_state.memories = {}


def create_session(title: str = "新对话") -> str:
    session_id = str(uuid.uuid4())
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    user_id, role = get_current_user_info()

    if "sessions" not in st.session_state:
        st.session_state.sessions = {}

    st.session_state.sessions[session_id] = {
        "name": title,
        "created_at": now,
        "messages": [],
        "user_id": user_id,
        "role": role,
    }

    st.session_state.current_session = session_id
    save_sessions()
    return session_id


def delete_session(session_id: str):
    if "sessions" in st.session_state and session_id in st.session_state.sessions:
        del st.session_state.sessions[session_id]

    if "memories" in st.session_state and session_id in st.session_state.memories:
        del st.session_state.memories[session_id]

    if st.session_state.get("current_session") == session_id:
        remaining = list(st.session_state.sessions.keys())
        if remaining:
            st.session_state.current_session = remaining[0]
        else:
            st.session_state.current_session = None

    all_sessions = load_all_sessions()
    if session_id in all_sessions:
        del all_sessions[session_id]
        save_all_sessions(all_sessions)
    else:
        save_sessions()


def switch_session(session_id: str):
    if "sessions" in st.session_state and session_id in st.session_state.sessions:
        st.session_state.current_session = session_id


def get_current_session() -> dict:
    session_id = st.session_state.get("current_session")
    if not session_id:
        return None
    return st.session_state.sessions.get(session_id)


def add_message(role: str, content: str, sources: list = None):
    session_id = st.session_state.get("current_session")
    if not session_id or "sessions" not in st.session_state:
        return

    if session_id not in st.session_state.sessions:
        return

    message = {"role": role, "content": content}
    if sources is not None:
        message["sources"] = sources

    st.session_state.sessions[session_id]["messages"].append(message)

    if role == "user" and len(st.session_state.sessions[session_id]["messages"]) == 1:
        st.session_state.sessions[session_id]["name"] = content[:20] + ("..." if len(content) > 20 else "")

    save_sessions()


def get_messages() -> list:
    session = get_current_session()
    if not session:
        return []
    return session.get("messages", [])


def rename_session(session_id: str, new_name: str):
    if "sessions" in st.session_state and session_id in st.session_state.sessions:
        st.session_state.sessions[session_id]["name"] = new_name
        save_sessions()
