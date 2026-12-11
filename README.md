# Nomadly: AI Travel Assistant

An agentic AI travel assistant. Tell it where you want to go, and it checks the weather, finds places on a map, explains the history of landmarks, estimates budgets, suggests hotels, splits trip expenses, and walks you through a (simulated) booking.

Built with free tools only: Groq, Streamlit, Open-Meteo, Wikipedia, OpenStreetMap and Firebase.

**Live demo:** _add your Streamlit link here_

![Screenshot](docs/screenshot.png)
_Add a screenshot at `docs/screenshot.png`, or delete these two lines._

---

## Features

| Feature | How it works |
|---|---|
| **Place history and specialties** | Wikipedia summaries via the REST API |
| **Weather forecast** | Open-Meteo (no API key needed) |
| **Nearby food, sights, stays on a map** | OpenStreetMap Overpass API plus an interactive Folium map |
| **Budget estimates** | Deterministic Python calculator driven by `data.json` rates |
| **Hotel suggestions** | Search over a sample hotel dataset (swappable for a real API) |
| **Trip expense splitter** | Equal split with a minimal-payments settlement |
| **Simulated booking** | Validated booking flow with a confirmation ID, no payment |
| **Accounts and saved trips** | Firebase Auth and Firestore, plus a guest mode |
| **Tool "passport stamps"** | The UI shows which tools the agent used for each answer |

## How it works

The LLM is the planner and the Python tools do the work. The model never executes anything itself: it asks for a tool by name, and the app runs it only if it is on an allow-list.

```mermaid
flowchart TD
    User([User]) --> UI[Streamlit UI]
    UI <--> Auth[Firebase Auth]
    UI <--> DB[(Firestore history)]
    UI --> Guards[Input checks and rate limits]
    Guards --> Loop[Agent loop]
    Loop <--> LLM[Groq LLM]
    Loop --> Tools{Tools}
    Tools --> T1[Weather, Place info, Nearby]
    Tools --> T2[Budget, Splitter]
    Tools --> T3[Hotels, Booking]
    T1 --> API[Free public APIs]
    T2 --> PY[Python logic]
    T3 --> JSON[data.json sample data]
```

1. The user sends a message. The UI validates it and applies per-user and global rate limits.
2. The agent loop sends the conversation and the tool list to the LLM.
3. If the LLM requests tools, the loop runs them and feeds the results back. This repeats until the LLM answers in plain text.
4. The UI shows the reply, any map, and a stamp for each tool used. Logged-in users have the chat saved to Firestore.

## Design decisions

- **LLM plans, Python calculates.** Budgets and expense splits are computed in code, never by the model, so the numbers are exact and testable.
- **A closed set of tools.** The agent can only call the functions registered in `agent/schemas.py`. There is no code execution tool, so no sandbox is needed.
- **Tools never raise.** Each tool returns an `{"error": ...}` dict that the LLM can explain to the user, instead of crashing the app.
- **Swappable data sources.** Hotels and bookings sit behind a tool interface. Replacing `data.json` with a real API changes one file.
- **Context management.** The conversation is trimmed to a sliding window, cutting only at user messages so tool calls are never separated from their results.
- **Money in integers.** The splitter works in paise to avoid floating-point errors.
- **Configurable model.** Hosted model IDs get retired, so the model name comes from the `GROQ_MODEL` environment variable.

## Security and safety

- API keys live in `.env` or Streamlit secrets and are excluded from git.
- Message length limits, plus per-user and app-wide rate limits to protect the free API quota.
- All tool arguments are validated (types, ranges, allowed values).
- Tool output is treated as data, not instructions, to reduce prompt-injection risk.
- Firestore data is stored under the authenticated user's ID only. Direct client access is blocked by security rules, and users can delete their saved trips.
- Guest mode never saves anything.

## Tech stack

Python, Streamlit, Groq API (open-weight LLM with tool calling), Open-Meteo, Wikipedia REST API, OpenStreetMap (Overpass), Folium, Firebase Auth and Firestore, pytest.

## Project structure

```
travel-assistant/
├── app.py              # Streamlit UI and chat flow
├── auth.py             # Firebase login, signup and guest mode
├── storage.py          # Save, load and delete chats in Firestore
├── style.py            # Custom CSS theme
├── config.py           # Settings, limits and secret loading
├── data.json           # Sample hotels and cost rates
├── agent/
│   ├── loop.py         # Agent loop and history trimming
│   ├── schemas.py      # Tool definitions and allow-list
│   └── guards.py       # Input validation and rate limiting
├── tools/
│   ├── weather.py  places.py  nearby.py
│   ├── budget.py   hotels.py  splitter.py  booking.py
│   └── _data.py        # Shared data.json loader
└── tests/              # pytest tests for the pure-Python logic
```

## Getting started

**Requirements:** Python 3.10 or newer and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone <your-repo-url>
cd travel-assistant

python -m venv .venv
# Windows:  .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate

python -m pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_key
```

Run the app:

```bash
python -m streamlit run app.py
```

Click **Continue as guest** to try it without an account.

### Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `GROQ_API_KEY` | Yes | LLM access |
| `GROQ_MODEL` | No | Override the default model ID |
| `FIREBASE_API_KEY` | For login | Firebase web API key |
| `FIREBASE_KEY_PATH` | For saved trips (local) | Path to the Firebase service account JSON |
| `FIREBASE_SERVICE_ACCOUNT` | For saved trips (cloud) | The service account JSON as a string |

### Firebase setup (optional)

1. Create a project in the [Firebase console](https://console.firebase.google.com).
2. **Authentication → Get started → Email/Password → Enable.**
3. Copy the **Web API key** from Project settings into `FIREBASE_API_KEY`.
4. **Firestore Database → Create database**, and set the rules to deny direct client access (the app uses the admin SDK):
   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{db}/documents {
       match /{document=**} { allow read, write: if false; }
     }
   }
   ```
5. **Project settings → Service accounts → Generate new private key.** Save it as `firebase-key.json` and set `FIREBASE_KEY_PATH=firebase-key.json`.

Never commit `.env` or `firebase-key.json`.

## Running the tests

```bash
python -m pytest
```

The tests cover the budget calculator, hotel search, expense splitter, booking validation and guards. They run offline and do not call any API.

## Deployment (Streamlit Community Cloud)

1. Push the repo to GitHub, confirming that `.env` and `firebase-key.json` are not included.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) with `app.py` as the entry point.
3. Under **Settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "..."
   FIREBASE_API_KEY = "..."
   FIREBASE_SERVICE_ACCOUNT = '''
   { paste the service account JSON here }
   '''
   ```
4. Deploy, then test guest mode, login and a saved chat on the live URL.

## Limitations

- **Hotel data is sample data**, not live inventory, and **bookings are simulated**: no payment is taken and nothing is reserved.
- **Budgets are rough estimates** based on average daily costs in `data.json`, and exclude flights and long-distance travel.
- **Nearby places depend on OpenStreetMap coverage**, which varies by area, and the free Overpass server can be slow or busy.
- **Free-tier limits apply** (LLM rate limits, hosting that sleeps when idle). The in-memory rate limiter resets when the app restarts.
- **Hosted models are retired over time.** If you see a "model not found" error, set `GROQ_MODEL` to a current model from Groq's model list.

## Future work

- Real hotel and transport APIs behind the existing tool interfaces
- Unequal expense splits and per-trip expense tracking
- Itinerary export to PDF
- Remembered traveler preferences across trips
- RAG over curated travel guides

## License

Add a license (for example MIT) before publishing.
