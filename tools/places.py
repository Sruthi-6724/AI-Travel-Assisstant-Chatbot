from urllib.parse import quote

import requests

from config import HTTP_TIMEOUT, USER_AGENT

HEADERS = {"User-Agent": USER_AGENT}
SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"
SEARCH_URL = "https://en.wikipedia.org/w/api.php"


def _summary(title: str):
    r = requests.get(SUMMARY_URL + quote(title.replace(" ", "_")),
                     headers=HEADERS, timeout=HTTP_TIMEOUT)
    return r.json() if r.status_code == 200 else None


def get_place_info(place: str) -> dict:
    """History and key facts about a place from Wikipedia. Never raises."""
    try:
        data = _summary(place)
        if data is None:  # exact title failed, so search for the closest page
            s = requests.get(SEARCH_URL, headers=HEADERS, timeout=HTTP_TIMEOUT,
                             params={"action": "query", "list": "search",
                                     "srsearch": place, "format": "json",
                                     "srlimit": 1}).json()
            hits = s.get("query", {}).get("search", [])
            if not hits:
                return {"error": f"No information found for '{place}'."}
            data = _summary(hits[0]["title"])
            if data is None:
                return {"error": f"No information found for '{place}'."}

        return {"title": data.get("title"),
                "summary": data.get("extract", "")[:1500],   # keep tokens low
                "url": data.get("content_urls", {}).get("desktop", {}).get("page")}
    except (requests.RequestException, ValueError):
        return {"error": "Wikipedia is unavailable right now. Try again shortly."}