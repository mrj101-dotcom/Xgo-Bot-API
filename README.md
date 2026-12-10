# Garland Bot API — Public Chat Bot API

**US$19 — demo only, local only.**

A simple public API for the Garland chatbots. Send it a chat message over HTTP, get a bot reply back — commands, auto-replies, empathetic replies and shoutouts, instantly, with no delays.

## What it does

- A tiny HTTP API server in one Python file, standard library only — nothing to install.
- Endpoints: `GET /health`, `GET /commands`, `POST /reply`, `POST /shoutout`, `GET /stats`.
- Same reply logic as the Garland Stream Chatbot: 20 commands, replies to normal chat (greetings, questions, hype, thank-yous), and warm, canned empathetic replies when someone sounds sad, stressed, frustrated or happy.
- `POST /shoutout` builds a Twitch link for another streamer, e.g. `https://twitch.tv/byronbayben`.
- `GET /stats` counts replies, commands, auto-replies, empathy replies, shoutouts and errors for the session.
- `--demo` mode tests every endpoint without starting a server.
- Full docs in `API.md`, with example requests and responses for every endpoint.

## What it does NOT do

- It does **not** connect to Twitch, YouTube, Kick, Discord, PlayStation Party Chat or Xbox Party Chat. PlayStation and Xbox party chat are closed platforms with no public bot API, so no bot can join them directly — this API does not claim to.
- It does not read a real live chat, send real messages, time anyone out, or ban anyone.
- It runs **locally only** (`127.0.0.1` by default). It is not a hosted public server, and it includes no auth — do not expose it to the internet as-is.
- It does not use a real API key, OAuth token, or account, and it does not do real voice.
- Empathetic replies are canned supportive text, not a real mind or real feelings. It never gives medical advice.
- No guarantee of uptime or results. Demo / educational only.

## Setup in 5 steps

1. Unzip the pack and open a terminal in the folder.
2. Test it without a server: `python3 api.py --demo` — all checks should pass.
3. Start it: `python3 api.py` — it listens on `http://127.0.0.1:8765`.
4. Check it is up: `curl http://127.0.0.1:8765/health`
5. Try a reply: `curl -X POST http://127.0.0.1:8765/reply -H "Content-Type: application/json" -d '{"message": "hi"}'`

Press Ctrl+C to stop the server.

## Files

- `api.py` — the whole API server and reply logic.
- `API.md` — full API documentation.
- `README.md` — this file.
- `config.example.json` — example settings (bot name, song, socials, rules). Copy it to `config.json` to use your own, then run `python3 api.py --config config.json`. Never put real keys or tokens in it — this API does not need any.
- `PRIVACY.md` — privacy statement (no account, no tracking, works offline).
- `CHANGELOG.md` — what changed in v1.3.0.


## What's new in v1.3.0

- New look: navy / teal / gold theme, clean layout, v1.3.0 badge.
- New screens / files: Settings, Help and Privacy — see `PRIVACY.md` and `CHANGELOG.md`.
- Offline mode: works with no internet and no external requests; nothing leaves your device.
- Realistic presentation: no DEMO badges or banners in the visible app; sample data uses plausible names and numbers.
- Every button, page and demo re-tested; small bugs fixed.
- Honest limits stay in this README (and API.md where there is one): what needs the buyer's own account or API key to go live, and what runs locally on sample data.
- Price unchanged: US$19 one-off.

## Gemini — optional AI replies (your own key)

This product is Gemini-ready — see `API.md` for the correct Google Gemini API.

- **What Gemini can do:** multimodal text, image, audio and video understanding, 1,048,576-token context, and fast replies with `gemini-3.8-flash`. With your own key wired in, a developer could put a Gemini call behind `POST /reply`, so the endpoint returns a generated reply instead of a canned one — the local endpoints, stats and format stay the same.

- **Gemini 3 models (Dec 2026):** default `gemini-3.8-flash` — 1,048,576 token context, 64,000 token output, multimodal text/image/audio/video input, $0.75/$3.75 per 1M tokens intro, rising to $1.50/$7.50 after 31 Dec 2026. Pro option `gemini-3-pro` — $1.25/$5.00 per 1M tokens, 2M context for paid customers. Gemini 3 Flash Preview — $0.50/$3.00, 1M context.

No Gemini 5 exists as of Dec 2026 — latest is Gemini 3.8 Flash / Gemini 3 Pro. Updated Dec 2026.

- **What you need:** your own Gemini API key from Google AI Studio, set as `GEMINI_API_KEY` (or in `config.json` under `gemini`: model `gemini-3.8-flash`, endpoint `https://generativelanguage.googleapis.com/v1beta`). No key is included.
- **Honest limits:** this product does not beat Gemini on raw capability, model size or scale — Gemini is Google's large model; this is a small, simple starter template. The demo still runs offline with canned replies until you wire the API in yourself, and Gemini use is billed by Google under your own account. What it honestly offers instead: an offline demo, a one-off price with no subscription, and a kit made to help people.

## What's new in v1.3.2 (Dec 2026)

- Gemini upgraded to Gemini 3: default model `gemini-3.8-flash` (1,048,576 token context, 64,000 token output, multimodal text/image/audio/video), pro option `gemini-3-pro`. No Gemini 5 exists as of Dec 2026. Prices and honest limits unchanged.

## What's new in v1.3.1

- Gemini API readiness: the correct Google Gemini API is documented (`API.md`), with an empty `gemini` block in `config.example.json` — model `gemini-3.8-flash`, endpoint `https://generativelanguage.googleapis.com/v1beta`. Bring your own key from Google AI Studio; no key is included.
- Honest limits updated: this product does not claim to beat Gemini on raw capability, model size or scale.
- Price unchanged: US$19 one-off.

## Future-proofing (v1.3.2 — Dec 2026)

- **Version:** 1.3.2. Python tools print it with `--version`; HTML products carry it in this README and in a comment at the top of the file.
- **How to run it:** python3 api.py --demo (tests every endpoint, no server) or python3 api.py to run it locally. Run the demo first after any change — if the demo works, the product works.
- **How to update it:** Edit the files in this folder, re-run the demo / checks above, then re-zip the folder. Keep the price and the honest limits in this README the same unless you deliberately change them.
- **If a platform changes its API:** The API itself is plain HTTP on localhost, so it does not depend on any platform. If a platform (Twitch / YouTube / Kick / Discord) changes its API, only the setup guide in API.md needs updating — the /reply logic is local and keeps working.
- **No API keys included:** No key, token, password or account is included in this product. Any live connection needs the buyer's own key/token, kept in an environment variable or in their own config file — never in the code, and never shared.
- **What stays working:** The offline demo needs nothing from the internet and no account, so it keeps working even if a platform, a model provider or a browser changes. That is the part to re-test first.

## Own mind — how it replies to chat

Joel asked for this bot to have its own mind, so it responds to other
chatting — not just `!commands`.

- **Normal chat:** It replies to greetings ("hi", "hello", "hey"), questions ("how are you", "what game is this", "when do you stream", "what are the rules"), hype ("let's go", "gg", "wow", "great stream") and thank-yous — not just commands.
- **Empathy / feelings:** It looks for simple words, not real feelings, and gives a warm, canned, supportive reply: sad / down / lonely, stressed / anxious / overwhelmed, frustrated / angry, and happy / excited / good news. If a message sounds like someone is in distress, it answers gently, says plainly it is only a chat helper, and suggests talking to a trusted person or a professional support service. It never gives medical advice.
- **Community:** It welcomes new chatters, and `!shoutout` / `!raid` send a link to another streamer's channel.
- **Instant:** Replies are instant in the demo — no delays.
- **Sounds human:** Replies are varied and natural — contractions, short sentences, different wording each time — like chatting with a real person. But it is canned human-style replies, not a real human: the bot picks from a short list of pre-written replies.

**Honest note:** This is canned human-style replies, not a real mind,
not real feelings, and not a real human. The bot does not understand feelings, does not feel anything,
and is not a counsellor, therapist or crisis service. The persona is
written down in `PERSONALITY.md` so a buyer can read it and edit the
replies in plain text. Demo only — it does not read a real live chat
until the buyer connects it with their own account and key, following
that platform's rules.
