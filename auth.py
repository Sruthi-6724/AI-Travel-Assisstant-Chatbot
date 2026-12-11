import uuid

import requests
import streamlit as st

from config import HTTP_TIMEOUT, get_secret

BASE = "https://identitytoolkit.googleapis.com/v1/accounts"

# Firebase error code -> message shown to the user
FRIENDLY = {
    "EMAIL_EXISTS": "That email is already registered. Try the Log in tab.",
    "EMAIL_NOT_FOUND": "Wrong email or password.",
    "INVALID_PASSWORD": "Wrong email or password.",
    "INVALID_LOGIN_CREDENTIALS": "Wrong email or password.",
    "WEAK_PASSWORD": "Password must be at least 6 characters.",
    "INVALID_EMAIL": "That email address looks invalid.",
    "MISSING_EMAIL": "Enter an email address.",
    "MISSING_PASSWORD": "Enter a password.",
    "USER_DISABLED": "This account has been disabled.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many attempts. Wait a few minutes and try again.",
    "OPERATION_NOT_ALLOWED": "Email/password sign-in is not turned on in your Firebase project.",
    "PASSWORD_LOGIN_DISABLED": "Email/password sign-in is not turned on in your Firebase project.",
    "ADMIN_ONLY_OPERATION": "Sign-ups are disabled in your Firebase project settings.",
    "CONFIGURATION_NOT_FOUND": ("Authentication isn't set up in your Firebase project yet. "
                                "Open Authentication in the Firebase console and click Get started."),
}


def _api_key():
    """Read the Firebase web API key, tolerating stray quotes or spaces in .env."""
    key = get_secret("FIREBASE_API_KEY")
    return key.strip().strip('"').strip("'") if key else None


def _call(endpoint, email, password):
    """Call Firebase Auth. Returns (user_dict, None) or (None, error_message)."""
    if not email or not password:
        return None, "Enter both your email and a password."
    if "@" not in email:
        return None, "That email address looks invalid."

    key = _api_key()
    if not key:
        return None, "Login is not set up yet (missing FIREBASE_API_KEY). Use guest mode."

    try:
        r = requests.post(f"{BASE}:{endpoint}", params={"key": key}, timeout=HTTP_TIMEOUT,
                          json={"email": email, "password": password, "returnSecureToken": True})
        data = r.json()
    except (requests.RequestException, ValueError):
        return None, "Could not reach the login service. Check your internet and try again."

    if "error" in data:
        message = data["error"].get("message", "")
        print("FIREBASE AUTH ERROR:", message)   # visible in the terminal only
        if "API key not valid" in message or "API_KEY_INVALID" in message:
            return None, "The Firebase API key looks wrong. Check FIREBASE_API_KEY in .env."
        code = message.split(" ")[0]
        return None, FRIENDLY.get(code, "Login failed. Check your details and try again.")

    return {"uid": data["localId"], "email": data["email"]}, None


def require_login():
    """Return the logged-in user dict, or draw the login screen and stop the page."""
    if st.session_state.get("user"):
        return st.session_state["user"]

    login_tab, signup_tab = st.tabs(["Log in", "Create account"])
    for tab, label, endpoint, key in ((login_tab, "Log in", "signInWithPassword", "li"),
                                      (signup_tab, "Create account", "signUp", "su")):
        with tab:
            with st.form(f"{key}_form"):
                email = st.text_input("Email", key=f"{key}_email")
                password = st.text_input("Password", type="password", key=f"{key}_pw")
                submitted = st.form_submit_button(label)
            if submitted:
                user, err = _call(endpoint, email.strip(), password)
                if err:
                    st.error(err)
                else:
                    st.session_state["user"] = user
                    st.rerun()

    st.markdown("Just looking around?")
    if st.button("Continue as guest"):
        st.session_state["user"] = {"uid": "guest-" + uuid.uuid4().hex[:10],
                                    "email": None, "guest": True}
        st.rerun()
    st.stop()