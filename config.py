import os
from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables

APP_NAME = "NOMADLY"   # rename to whatever you like

# LLM
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# Limits
MAX_DAYS = 30
MAX_PEOPLE = 50
MAX_INPUT_CHARS = 1000
RATE_LIMIT_MESSAGES = 20     # per user
RATE_LIMIT_WINDOW = 3600     # seconds
GLOBAL_LIMIT = 150           # messages per hour for the whole app (protects your free quota)

# Networking
HTTP_TIMEOUT = 10
USER_AGENT = "TravelAssistantDemo/1.0 (student project)"


def get_secret(name):
    """Local: read .env. Streamlit Cloud: read st.secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None