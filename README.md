# Campus Pool

Private prototype for Swiggy Food for Thought 2.0. Campus Pool is a hostel group chat that builds one shadow cart, applies a cash-on-delivery coupon, and splits the bill. Hostel Demand Radar is a simulated forecast for nine invented hostels.

Nothing in this app places a Swiggy order, books a Dineout table, or updates a Swiggy cart. Mock data is the default. Do not put a real API key in the repo.

## Setup

Python 3.12 and Node 22.

```bash
cd services/api
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
cd ../../apps/web
npm install
```

Copy `.env.example` to `.env` and leave the values empty for the no-key demo.

| Name | Empty default |
| --- | --- |
| `SWIGGY_MODE` | `mock` |
| `SWIGGY_ACCESS_TOKEN` | unused in mock |
| `LLM_API_KEY` | keyword parser only; no model request |
| `LLM_BASE_URL` | `https://api.openai.com/v1` |
| `LLM_MODEL` | `gpt-4o-mini` |
| `API_PROXY_URL` | `http://127.0.0.1:8000` |

Any OpenAI-compatible chat endpoint can drive parsing and Poolie rewording. For Google Gemini:

```bash
LLM_API_KEY=your-google-ai-studio-key
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=gemini-2.5-flash
```

Leave `LLM_API_KEY` empty to keep the deterministic keyword parser. Do not commit a real key.

`mock` replays fixtures labelled Simulated Swiggy data. `live` calls Swiggy's read-only MCP tools with the token you set yourself. Any other mode is rejected. Rooms live in the API process memory. Restarting the API clears them. Start the apps, then press Play.

## Run

```bash
bash scripts/dev.sh
```

The API listens on `127.0.0.1:8000`. The web app listens on `127.0.0.1:3000`. The browser calls `/backend/api/...` on the web origin. Open http://127.0.0.1:3000.

Docker Compose publishes the same loopback ports. Containers listen on `0.0.0.0`. No image is pushed.

```bash
docker compose up --build
```

## Three-minute demo

Leave `LLM_API_KEY` empty.

1. Landing (about 20 seconds). Open Campus Pool. Point at Hostel chat and Demand radar.
2. Chat (about 90 seconds). Open Hostel chat. Press **Play hostel chat**. Four lines appear with Poolie's reply under each, one pair every 700 ms. After the fourth pair, Spice Route Kitchen shows Paneer Roll, Chicken Dum Biryani, Egg Roll, and Veg Manchurian. Coupon `POOL50`. Grand total ₹566. Dues ₹124, ₹184, ₹114, and ₹144.
3. Dineout (about 30 seconds). The Terrace Cafe, ₹350 a head, free 8:30 PM, shown and not booked. Press **Confirm in Swiggy app**. The sentence is "No order was placed. The Swiggy cart was not changed."
4. Radar (about 60 seconds). Open Demand radar. Read the footnote, the Friday 11 December 2026 one-step heatmap, move the incentive slider, and read Campus Streaks. Each hostel's target uses that hostel's own historical late-night average.

Press Play again. The room resets and the totals stay the same. You can also tap a roommate and send the four scripted lines yourself.
