import time
from collections import defaultdict, deque

from config import MAX_INPUT_CHARS, RATE_LIMIT_MESSAGES, RATE_LIMIT_WINDOW

# Lives in server memory, so it resets when the app restarts. Fine for a demo.
_hits = defaultdict(deque)


def check_message(text):
    """Validate a user message. Returns (ok, error_message)."""
    text = (text or "").strip()
    if not text:
        return False, "Type a message first."
    if len(text) > MAX_INPUT_CHARS:
        return False, f"That message is too long. Keep it under {MAX_INPUT_CHARS} characters."
    return True, ""


def check_rate_limit(key, limit=RATE_LIMIT_MESSAGES, window=RATE_LIMIT_WINDOW, now=None):
    """Sliding-window rate limit. Returns (ok, seconds_to_wait).

    key:    who is being limited (a user id, or "global")
    limit:  max messages allowed inside the window
    window: window length in seconds
    now:    current time (only passed in by tests)
    """
    now = time.time() if now is None else now
    q = _hits[key]
    while q and now - q[0] > window:   # forget hits older than the window
        q.popleft()
    if len(q) >= limit:
        return False, int(window - (now - q[0])) + 1
    q.append(now)
    return True, 0