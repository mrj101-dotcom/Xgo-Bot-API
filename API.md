# Garland Bot API — API Documentation

**US$19 — demo only, local only.**

A simple public API for the Garland chatbots. A developer calls it over HTTP and gets a bot reply back — the same reply logic as the Garland Stream Chatbot (commands, auto-replies, empathetic replies, shoutouts), with no delays.

> **Honest limits, up front:** this API runs on your own computer only. It does **not** connect to Twitch, YouTube, Kick, Discord, PlayStation Party Chat or Xbox Party Chat. PlayStation and Xbox party chat are closed platforms with no public bot API, so no bot can join them directly — this API does not claim to. It does not read a real live chat, send real messages, or do real voice. It includes no auth, so do not expose it to the internet as-is.

## Quick start

```bash
python3 api.py --demo        # test every endpoint, no server
python3 api.py               # start on http://127.0.0.1:8765
python3 api.py --port 8000   # start on a different port
```

Python 3 only, standard library only — nothing to install.

## Endpoints

Base URL (local): `http://127.0.0.1:8765`

### GET /health

Is the API up?

```bash
curl http://127.0.0.1:8765/health
```

Response:

```json
{"status": "ok", "service": "Garland Bot API", "version": "1.3.2", "bot": "GarlandBot"}
```

### GET /commands

The 20 commands the bots understand.

```bash
curl http://127.0.0.1:8765/commands
```

Response: `{"commands": {"!hello": "Say hello to the chat.", ...}}`

### POST /reply

Send a chat message, get a bot reply. Instant, no delay.

```bash
curl -X POST http://127.0.0.1:8765/reply \
  -H "Content-Type: application/json" \
  -d '{"message": "hi"}'
```

Response:

```json
{"message": "hi", "reply": "Hey, welcome in! How's your day going?", "type": "auto_reply", "bot": "GarlandBot"}
```

`type` is one of: `command`, `auto_reply`, `empathy`, `none` (no reply needed).

More examples:

| Request message | Reply type | Example reply |
|---|---|---|
| `!song` | `command` | `Now playing: Golden Hour — Coolum Coast Walks` |
| `!shoutout CoolumCoastWalks` | `command` | `Go check out coolumcoastwalks at https://twitch.tv/coolumcoastwalks — give them some love!` |
| `I'm feeling sad today` | `empathy` | `That sounds tough — take your time, you're welcome here. If it gets heavy, please talk to someone you trust.` |
| `what game is this` | `auto_reply` | `We're playing tonight — check !game for the title!` |
| `!helo` | `command` | `Hmm, I don't know that one — try !commands to see what I can do.` |

Errors (HTTP 400):

- Missing / non-string `message`: `{"error": "POST /reply needs JSON like {\"message\": \"hi\"}"}`
- Message over 500 characters: `{"error": "message must be 500 characters or fewer"}`
- Invalid JSON body: `{"error": "invalid JSON body"}`

### POST /shoutout

Send a streamer name, get a Twitch link back.

```bash
curl -X POST http://127.0.0.1:8765/shoutout \
  -H "Content-Type: application/json" \
  -d '{"streamer": "ByronBayBen"}'
```

Response:

```json
{"streamer": "ByronBayBen", "link": "https://twitch.tv/byronbayben", "reply": "Go check out ByronBayBen at https://twitch.tv/byronbayben — give them some love!"}
```

Bad names (spaces, symbols, under 3 or over 25 characters) return HTTP 400 with a clear error. No real lookup is done — the link is built from the name you send.

### GET /stats

How many replies this session (resets when the server restarts).

```bash
curl http://127.0.0.1:8765/stats
```

Response:

```json
{"stats": {"replies": 12, "commands": 5, "auto_replies": 4, "empathy_replies": 3, "shoutouts": 2, "errors": 0}}
```

Unknown endpoints return HTTP 404 with a hint listing the real endpoints.

### GET /privacy

The privacy statement: local only, no account, no tracking, no personal data collected.

```bash
curl http://127.0.0.1:8765/privacy
```

### GET /help

The endpoint list and where the docs live.

```bash
curl http://127.0.0.1:8765/help
```

## How a developer could use it

1. **From a web app / overlay:** run `api.py` on the same computer, then `fetch("http://127.0.0.1:8765/reply", ...)` from your page's JavaScript and show the reply in your overlay. The Console Chat Companion and Party Chat Bot demos are the natural partners for this.
2. **From a Discord bot:** call `POST /reply` from your bot's message handler and post the returned `reply` into the channel. Your Discord bot still needs its own token and the Discord API — this API only writes the reply text.
3. **From a stream bot:** the Twitch setup in the Stream Chatbot (`twitch_setup.py`) already reuses the same reply logic in-process; this API is the HTTP version of that same logic, for tools that talk HTTP instead of Python.
4. **From the command line:** `curl` as above, or any HTTP client in any language.

## What it does NOT do

- No connection to Twitch, YouTube, Kick, Discord, or any console party chat.
- No real live chat reading, no real messages sent, no timeouts or bans.
- No auth, no rate limiting, no hosting — it binds to `127.0.0.1` by default on purpose. If you bind it to a public host, add auth and rate limiting first, and accept the risk yourself.
- No real voice, no real feelings — empathetic replies are canned, supportive text, never medical advice.
- No guarantee of uptime or results. Demo / educational only.

## Editing it

- Change the replies in `get_reply()` in `api.py`.
- Change the bot name, song, socials and rules in `config.example.json` — copy it to `config.json` and run `python3 api.py --config config.json`.
- Add a new command: add it to `COMMANDS` and to the `if cmd == ...` block in `get_reply()`.

## Gemini (optional, your own key)


This product is **Gemini-ready**: it documents the correct Google Gemini API so a developer can wire it in with their own key. The demo itself runs offline with canned replies and does not call Gemini — no key is included, and none is needed to try it.

## The correct API (as of Dec 2026)

- **Provider:** Google Gemini API (Google AI Studio / Google Cloud)
- **Base URL:** `https://generativelanguage.googleapis.com/v1beta`
- **Default model:** `gemini-3.8-flash` — 1,048,576 token context, 64,000 token output, multimodal text/image/audio/video in, $0.75/$3.75 per 1M tokens intro, rising to $1.50/$7.50 after 31 Dec 2026.
- **Pro option:** `gemini-3-pro` — $1.25/$5.00 per 1M tokens, 2M context for paid customers.
- **Preview option:** `gemini-3-flash-preview` — $0.50/$3.00 per 1M tokens, 1M context.
- **Generate endpoint:** `POST /v1beta/models/gemini-3.8-flash:generateContent`
- **Auth:** API key in the `x-goog-api-key` header (or `?key=` query parameter)
- **Get a key:** the buyer creates their own free key at Google AI Studio (aistudio.google.com). No key is included in this product.

## Example request

```bash
curl -X POST "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent" \
  -H "Content-Type: application/json" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -d '{"contents": [{"parts": [{"text": "Say hello to the chat!"}]}]}'
```

## Config

In `config.example.json` (copy it to `config.json` first):

```json
"gemini": {
  "api_key": "",
  "model": "gemini-3.8-flash",
  "pro_model": "gemini-3-pro",
  "endpoint": "https://generativelanguage.googleapis.com/v1beta"
}
```

Prefer the environment variable when you can:

```bash
export GEMINI_API_KEY='YOUR_KEY_HERE'
```

Never put a real key in code, in a shared file, or in chat. The placeholder above is empty on purpose.


No Gemini 5 exists as of Dec 2026 — latest is Gemini 3.8 Flash / Gemini 3 Pro. Updated Dec 2026.

## What Gemini can do (for this product)

- **Multimodal:** text, image, audio and video input, so a bot could react to a screenshot or an image a chatter shares (where the platform allows it).
- **Long context:** it can hold a long conversation history (1,048,576-token context on Gemini 3.8 Flash), so replies can stay on-topic across a whole stream.
- **Fast:** `gemini-3.8-flash` is built for low-latency replies, which suits live chat.
- With your own key wired in, a developer could put a Gemini call behind `POST /reply`, so the endpoint returns a generated reply instead of a canned one — the local endpoints, stats and format stay the same.

## Honest limits

- This product does **not** beat Gemini on raw capability, model size, or scale. Gemini is a large model run by Google; this is a small, simple starter template.
- Gemini is not built in: the demo replies are canned and offline. A developer still has to wire the API call into the reply path, keep their key secret, and follow Google's usage rules and rate limits.
- Gemini use is billed by Google under the buyer's own account (free-tier limits apply) — that cost is not included in this product's one-off price.
- What this product honestly offers instead: a simple offline demo, a one-off price with no subscription, and a kit made to help people.
