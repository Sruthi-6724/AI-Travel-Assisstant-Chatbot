import json

import firebase_admin
import streamlit as st
from firebase_admin import credentials, firestore

from agent.loop import trim_history
from config import get_secret

MAX_STORED_DISPLAY = 60


@st.cache_resource
def _db():
    """Connect once. Returns None if Firebase is not configured."""
    try:
        if not firebase_admin._apps:
            path = get_secret("FIREBASE_KEY_PATH")
            raw = get_secret("FIREBASE_SERVICE_ACCOUNT")   # used on Streamlit Cloud
            if path:
                cred = credentials.Certificate(path)
            elif raw:
                cred = credentials.Certificate(json.loads(raw) if isinstance(raw, str) else dict(raw))
            else:
                return None
            firebase_admin.initialize_app(cred)
        return firestore.client()
    except Exception as e:
        print("Firebase init failed:", e)
        return None


def storage_enabled():
    return _db() is not None


def _chats(uid):
    # The path always comes from the logged-in uid, never from user input
    return _db().collection("users").document(uid).collection("chats")


def save_chat(uid, chat_id, title, display, history):
    if _db() is None:
        return False
    try:
        _chats(uid).document(chat_id).set({
            "title": (title or "New trip")[:32],
            "display": display[-MAX_STORED_DISPLAY:],
            "history": trim_history(history, 30),
            "updated_at": firestore.SERVER_TIMESTAMP,
        }, merge=True)
        return True
    except Exception as e:
        print("save_chat failed:", e)
        return False


def list_chats(uid):
    if _db() is None:
        return []
    try:
        docs = (_chats(uid).order_by("updated_at", direction=firestore.Query.DESCENDING)
                .limit(20).stream())
        return [{"id": d.id, "title": d.to_dict().get("title", "Trip")} for d in docs]
    except Exception as e:
        print("list_chats failed:", e)
        return []


def load_chat(uid, chat_id):
    if _db() is None:
        return None
    try:
        doc = _chats(uid).document(chat_id).get()
        return doc.to_dict() if doc.exists else None
    except Exception as e:
        print("load_chat failed:", e)
        return None


def delete_chat(uid, chat_id):
    if _db() is None:
        return
    try:
        _chats(uid).document(chat_id).delete()
    except Exception as e:
        print("delete_chat failed:", e)


def delete_all(uid):
    if _db() is None:
        return
    try:
        for d in _chats(uid).stream():
            d.reference.delete()
    except Exception as e:
        print("delete_all failed:", e)