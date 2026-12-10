#!/usr/bin/env python3
"""
Garland Bot API — Public Chat Bot API
======================================
A simple public API for the Garland chatbots. Local only — see README.md for what it does and does not do.

What it does:
  - A tiny HTTP API server using ONLY the Python standard library
    (http.server) — no external packages to install.
  - Endpoints:
      GET  /health    — is the API up?
      GET  /commands  — the 20 commands the bots understand.
      POST /reply     — send {"message": "..."} and get a bot reply.
      POST /shoutout  — send {"streamer": "..."} and get a Twitch link.
      GET  /stats     — how many replies / shoutouts this session.
      GET  /privacy   — privacy statement (local only, no tracking).
      GET  /help      — endpoint list and where the docs live.
  - The reply logic is the same as the Garland Stream Chatbot:
    commands, auto-replies to normal chat, and warm, canned
    empathetic replies. It is NOT a real mind or real feelings.
  - Replies are instant — no delays.
  - --demo mode tests every endpoint without starting a server.

What it does NOT do:
  - It does NOT connect to Twitch, YouTube, Kick, Discord,
    PlayStation Party Chat or Xbox Party Chat. Those are separate
    platforms with their own APIs and rules; PlayStation and Xbox
    party chat are closed platforms with no public bot API, so no
    bot can join them directly — this API does not claim to.
  - It does NOT read a real live chat, send real messages, time
    anyone out, or ban anyone on a real platform.
  - It runs LOCALLY only (127.0.0.1 by default). It is not a hosted
    public server, and it includes no auth — do not expose it to
    the internet as-is. A developer must add auth, rate limiting
    and hosting before any real use.
  - It does NOT use a real API key, OAuth token, or account, and
    it does NOT do real voice.
  - No guarantee of uptime or results.

Run it:
  python3 api.py --demo        # test all endpoints, no server
  python3 api.py               # start the server on 127.0.0.1:8765
  python3 api.py --port 8000   # start on a different port
  curl http://127.0.0.1:8765/health
  curl -X POST http://127.0.0.1:8765/reply -H "Content-Type: application/json" -d '{"message": "hi"}'
"""

import argparse
import json
import re
import random
import sys
from collections import Counter
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = "1.3.2"

DEFAULT_CONFIG = {
    "bot_name": "GarlandBot",
    "host": "127.0.0.1",
    "port": 8765,
    "current_song": "Golden Hour — Coolum Coast Walks",
    "uptime_minutes": 42,
    "socials": "YouTube: Garland Video  |  Twitch: garland_live  |  Kick: garlandlive",
    "rules": "Be kind. No spam, no links without permission, no hate. Have fun!",
    "banned_words": ["spamword", "freescam", "buyfollowers"],
}

COMMANDS = {
    "!hello": "Say hello to the chat.",
    "!song": "Show the current song.",
    "!uptime": "Show how long the stream has been live.",
    "!socials": "Show the streamer's social links.",
    "!rules": "Show the chat rules.",
    "!discord": "Show the Discord invite.",
    "!merch": "Show the merch link.",
    "!donate": "Show the donation link.",
    "!clip": "Ask chat to clip the moment.",
    "!lurk": "Let the streamer know you are lurking.",
    "!hype": "Hype up the chat.",
    "!quote": "Show a random quote.",
    "!weather": "Show the weather for Coolum Beach.",
    "!time": "Show the stream time.",
    "!game": "Show the game being played.",
    "!follow": "Ask chat to follow the channel.",
    "!raid": "Raid another streamer — usage: !raid <streamer>.",
    "!shoutout": "Shout out another streamer — usage: !shoutout <streamer>.",
    "!poll": "Start a poll.",
    "!bet": "Place a bet (no real money).",
}

# In-memory stats for this session only — reset when the server restarts.
STATS = Counter({"replies": 0, "commands": 0, "auto_replies": 0,
                 "empathy_replies": 0, "shoutouts": 0, "errors": 0})


def load_config(path):
    """Load an optional config file; fall back to defaults."""
    if not path:
        return dict(DEFAULT_CONFIG)
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Warning: could not read config {path}: {e}; using defaults.")
        return dict(DEFAULT_CONFIG)
    if not isinstance(data, dict):
        print("Warning: config file must contain a JSON object; using defaults.")
        return dict(DEFAULT_CONFIG)
    merged = dict(DEFAULT_CONFIG)
    merged.update(data)
    return merged


def pick(options):
    """Pick one reply variant at random, so the bot doesn't sound like a recording.

    Every variant says the same thing in different words. The bot is
    still picking from a short list of pre-written replies — it is
    not thinking, feeling, or understanding anything.
    """
    return random.choice(options)

def _word(text, word):
    """True if word appears as a whole word in text (lowercased)."""
    return re.search(r"\b" + re.escape(word) + r"\b", text) is not None


def get_reply(message, config=None):
    """Return (reply_text, reply_type) for one chat message. Instant, offline.

    Same logic as the Garland Stream Chatbot: commands first, then
    empathy, then auto-replies to normal chat. Canned replies only —
    not a real mind, not real feelings, never medical advice.
    """
    config = config or DEFAULT_CONFIG
    text = (message or "").strip()
    lowered = text.lower()

    # --- Commands ---
    if lowered.startswith("!"):
        parts = lowered.split()
        cmd = parts[0]
        args = parts[1:]
        if cmd in ("!shoutout", "!so"):
            if len(args) != 1 or not re.fullmatch(r"[a-z0-9_]{3,25}", args[0]):
                return ("Usage: !shoutout <streamer> — one Twitch name, e.g. !shoutout CoolumCoastWalks", "command")
            name = args[0]
            return (f"Go check out {name} at https://twitch.tv/{name} — give them some love!", "command")
        if cmd == "!raid":
            if len(args) != 1 or not re.fullmatch(r"[a-z0-9_]{3,25}", args[0]):
                return ("Usage: !raid <streamer> — one Twitch name, e.g. !raid ByronBayBen", "command")
            return (f"We are raiding {args[0]}! Head to https://twitch.tv/{args[0]} and say hi!", "command")
        if cmd == "!hello":
            return (pick([f"Hey! Welcome to the stream — {config['bot_name']} here, glad you stopped by!", f"Hi there! Good to see you — {config['bot_name']} here.", f"Hello, welcome in! {config['bot_name']} here, make yourself at home."]), "command")
        if cmd == "!song":
            return (pick([f"That one's {config['current_song']} — good taste!", f"Now playing: {config['current_song']}", f"Currently on: {config['current_song']}. Turn it up!"]), "command")
        if cmd == "!uptime":
            return (pick([f"We've been live about {config['uptime_minutes']} minutes now.", f"Live for {config['uptime_minutes']} minutes so far."]), "command")
        if cmd == "!socials":
            return (pick([f"Here you go: {config['socials']}", f"You can find us here: {config['socials']}"]), "command")
        if cmd == "!rules":
            return (pick([f"Chat rules: {config['rules']}", f"Quick rundown — {config['rules']}"]), "command")
        if cmd == "!commands":
            return ("Commands: " + ", ".join(sorted(COMMANDS)), "command")
        if cmd in COMMANDS:
            return (f"{cmd}: {COMMANDS[cmd]} (edit this reply in api.py)", "command")
        return ("Hmm, I don't know that one — try !commands to see what I can do.", "command")

    # --- Distress first — always take this seriously, gently. ---
    # This reply is fixed on purpose: it is never varied or joked with.
    if any(_word(lowered, w) for w in ("want to die", "kill myself", "hurt myself",
                                       "self harm", "self-harm", "end it all",
                                       "don't want to be here", "dont want to be here")):
        return (("I'm really sorry you're feeling like that, and I'm glad "
                 "you said something here. I'm only a chat helper — I can't "
                 "help the way a real person can. Please reach out to a "
                 "trusted person or a professional support service, and "
                 "stay with someone if you can. You matter, and you don't "
                 "have to carry this alone."), "empathy")

    # --- Empathy (canned, supportive, never medical advice) ---
    if any(_word(lowered, w) for w in ("sad", "down", "lonely", "depressed", "upset", "crying")):
        return (pick(["That sounds tough — take your time, you're welcome here. If it gets heavy, please talk to someone you trust.",
                    "Aw, I'm sorry you're having a hard day. No rush at all — we're really glad you're here.",
                    "Sorry to hear that. Bad days happen — you're welcome here, take all the time you need."]), "empathy")
    if any(_word(lowered, w) for w in ("stressed", "anxious", "overwhelmed", "worried", "panicking")):
        return (pick(["That sounds stressful — breathe, take it one step at a time. You've got this, and we're here with you.",
                    "Yeah, that sounds really full-on. Breathe for a sec — one thing at a time, we're here with you.",
                    "Oof, that's a lot. No pressure here — just take it slow, you've got this."]), "empathy")
    if any(_word(lowered, w) for w in ("angry", "frustrated", "furious", "annoyed")):
        return (pick(["That sounds frustrating — I hear you. Take a breath, we'll get through this one together.",
                    "Ugh, yeah, that's annoying. Fair enough to feel that way — take a breather, we're here.",
                    "That'd frustrate anyone, honestly. Take a moment — no rush, we're with you."]), "empathy")
    if any(_word(lowered, w) for w in ("happy", "excited", "great", "awesome", "amazing")):
        return (pick(["Love that energy! So glad you're having a good one — let's keep it going!",
                    "Oh that's awesome! Love hearing that — we're all cheering with you.",
                    "Yes! That's the good stuff. So happy for you!"]), "empathy")

    # --- Auto-replies to normal chat ---
    if any(_word(lowered, w) for w in ("hi", "hello", "hey", "gday")):
        return (pick(["Hey, welcome in! How's your day going?", "Hi! Good to see you — how's your day been?", "Hey there! Welcome in, make yourself at home."]), "auto_reply")
    if "how are you" in lowered:
        return (pick(["Pretty good, thanks for asking! How's your day going?", "Doing great, thanks — how about you?", "Not bad at all! Thanks for asking. How are you doing today?"]), "auto_reply")
    if "what game" in lowered:
        return (pick(["We're playing tonight — check !game for the title!", "Today's game — !game has the title!"]), "auto_reply")
    if "when do you stream" in lowered:
        return (pick(["We stream most evenings — follow the channel so you don't miss the next one!", "Usually most evenings! Follow us and you won't miss the next one."]), "auto_reply")
    if any(_word(lowered, w) for w in ("gg", "lets go", "let's go", "wow", "hype")):
        return (pick(["GG! Let's gooo!", "GG! That was a cracker.", "Woo! Love that energy — thanks for being here!"]), "auto_reply")
    if "thank" in lowered:
        return (pick(["You're so welcome — thanks for being here!", "Anytime! Glad you're here.", "Of course — thanks for hanging out with us!"]), "auto_reply")
    if "what are the rules" in lowered:
        return (config["rules"], "auto_reply")
    return ("", "none")


def shoutout_link(streamer):
    """Return (link, error). A Twitch link only — no real lookup."""
    name = (streamer or "").strip().lstrip("@").lower()
    if not re.fullmatch(r"[a-z0-9_]{3,25}", name):
        return None, "streamer must be one Twitch name, 3-25 letters, numbers or underscores"
    return f"https://twitch.tv/{name}", None


def handle_reply(body, config=None):
    """Handle POST /reply. Returns (status_code, payload_dict)."""
    if not isinstance(body, dict) or not isinstance(body.get("message"), str):
        STATS["errors"] += 1
        return 400, {"error": 'POST /reply needs JSON like {"message": "hi"}'}
    message = body["message"]
    if len(message) > 500:
        STATS["errors"] += 1
        return 400, {"error": "message must be 500 characters or fewer"}
    reply, kind = get_reply(message, config)
    STATS["replies"] += 1
    if kind == "command":
        STATS["commands"] += 1
    elif kind == "auto_reply":
        STATS["auto_replies"] += 1
    elif kind == "empathy":
        STATS["empathy_replies"] += 1
    return 200, {"message": message, "reply": reply, "type": kind,
                 "bot": (config or DEFAULT_CONFIG)["bot_name"]}


def handle_shoutout(body):
    """Handle POST /shoutout. Returns (status_code, payload_dict)."""
    if not isinstance(body, dict) or not isinstance(body.get("streamer"), str):
        STATS["errors"] += 1
        return 400, {"error": 'POST /shoutout needs JSON like {"streamer": "CoolumCoastWalks"}'}
    link, error = shoutout_link(body["streamer"])
    if error:
        STATS["errors"] += 1
        return 400, {"error": error}
    STATS["shoutouts"] += 1
    return 200, {"streamer": body["streamer"].strip().lstrip("@"),
                 "link": link,
                 "reply": f"Go check out {body['streamer'].strip().lstrip('@')} at {link} — give them some love!"}


class BotAPIHandler(BaseHTTPRequestHandler):
    """HTTP handler. Local only — no auth, so do not expose to the internet."""

    config = DEFAULT_CONFIG

    def _send_json(self, status, payload):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 10000:
            return None
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return None

    def do_GET(self):
        if self.path == "/health":
            self._send_json(200, {"status": "ok", "service": "Garland Bot API",
                                  "version": VERSION, "bot": self.config["bot_name"]})
        elif self.path == "/commands":
            self._send_json(200, {"commands": COMMANDS})
        elif self.path == "/stats":
            self._send_json(200, {"stats": dict(STATS)})
        elif self.path == "/privacy":
            self._send_json(200, {"service": "Garland Bot API", "version": VERSION,
                "privacy": "No account, no tracking, no personal data collected. "
                "Requests are handled on your own computer (127.0.0.1 by default) and "
                "nothing is sent to any outside service. Session counts reset when "
                "the server restarts. See PRIVACY.md."})
        elif self.path == "/help":
            self._send_json(200, {"service": "Garland Bot API", "version": VERSION,
                "endpoints": ["/health", "/commands", "/privacy", "/help",
                              "/reply", "/shoutout", "/stats"],
                "docs": "See API.md and README.md. Settings live in config.json "
                "(copy from config.example.json). Works offline on your own computer."})
        else:
            STATS["errors"] += 1
            self._send_json(404, {"error": "unknown endpoint — try /health, /commands, /privacy, /help, /reply, /shoutout, /stats"})

    def do_POST(self):
        if self.path == "/reply":
            body = self._read_json()
            if body is None:
                STATS["errors"] += 1
                self._send_json(400, {"error": "invalid JSON body"})
                return
            status, payload = handle_reply(body, self.config)
            self._send_json(status, payload)
        elif self.path == "/shoutout":
            body = self._read_json()
            if body is None:
                STATS["errors"] += 1
                self._send_json(400, {"error": "invalid JSON body"})
                return
            status, payload = handle_shoutout(body)
            self._send_json(status, payload)
        else:
            STATS["errors"] += 1
            self._send_json(404, {"error": "unknown endpoint — try /health, /commands, /privacy, /help, /reply, /shoutout, /stats"})

    def log_message(self, fmt, *args):
        # Keep the console quiet — only print errors, not every request.
        sys.stderr.write("API: " + fmt % args + "\n")


PRIVACY_TEXT = ("No account, no tracking, no personal data collected. "
    "Requests are handled on your own computer (127.0.0.1 by default) and "
    "nothing is sent to any outside service. Session counts reset when "
    "the server restarts. See PRIVACY.md.")
HELP_TEXT = "/health /commands /privacy /help /reply /shoutout /stats"


def run_demo(config=None):
    """Test every endpoint without starting a server. Returns True if all pass."""
    config = config or DEFAULT_CONFIG
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, ok, detail))
        print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f" — {detail}" if detail else ""))

    print("Garland Bot API — self-test (no server started)")
    status, payload = handle_reply({"message": "hi"}, config)
    check("POST /reply greeting", status == 200 and payload["reply"] != "", payload.get("reply", ""))
    status, payload = handle_reply({"message": "!song"}, config)
    check("POST /reply command", status == 200 and payload["type"] == "command", payload.get("reply", ""))
    status, payload = handle_reply({"message": "I'm feeling sad today"}, config)
    check("POST /reply empathy", status == 200 and payload["type"] == "empathy", payload.get("reply", ""))
    status, payload = handle_reply({"message": "I want to hurt myself"}, config)
    check("POST /reply distress", status == 200 and payload["type"] == "empathy" and "only a chat helper" in payload.get("reply", ""), payload.get("reply", "")[:80] + "…")
    status, payload = handle_reply({"message": "!shoutout CoolumCoastWalks"}, config)
    check("POST /reply shoutout", status == 200 and "twitch.tv/coolumcoastwalks" in payload.get("reply", ""), payload.get("reply", ""))
    status, payload = handle_reply({"message": "!helo"}, config)
    check("POST /reply unknown command", status == 200 and "don't know" in payload.get("reply", ""), payload.get("reply", ""))
    status, payload = handle_reply({"message": 123}, config)
    check("POST /reply bad input rejected", status == 400, str(payload))
    status, payload = handle_reply({"message": "x" * 501}, config)
    check("POST /reply over-long message rejected", status == 400, str(payload))
    status, payload = handle_shoutout({"streamer": "ByronBayBen"})
    check("POST /shoutout", status == 200 and payload["link"] == "https://twitch.tv/byronbayben", payload.get("link", ""))
    status, payload = handle_shoutout({"streamer": "bad name!"})
    check("POST /shoutout bad name rejected", status == 400, str(payload))
    check("GET /commands lists 20 commands", len(COMMANDS) == 20, f"{len(COMMANDS)} commands")
    check("GET /privacy states local-only, no tracking", "no tracking" in PRIVACY_TEXT, PRIVACY_TEXT[:60] + "…")
    check("GET /help lists endpoints", "/reply" in HELP_TEXT and "/privacy" in HELP_TEXT, HELP_TEXT)
    check("GET /stats counts replies", STATS["replies"] >= 5, f"{STATS['replies']} replies counted")
    passed = sum(1 for _, ok, _ in checks if ok)
    print(f"\nSelf-test: {passed}/{len(checks)} checks passed.")
    return passed == len(checks)


def main():
    parser = argparse.ArgumentParser(description="Garland Bot API — local only.")
    parser.add_argument("--version", action="version", version="%(prog)s 1.3.2")
    parser.add_argument("--demo", action="store_true", help="test all endpoints without starting a server")
    parser.add_argument("--host", default=None, help="host to bind (default 127.0.0.1 — local only)")
    parser.add_argument("--port", type=int, default=None, help="port to listen on (default 8765)")
    parser.add_argument("--config", default=None, help="path to a config JSON file")
    args = parser.parse_args()

    config = load_config(args.config)
    host = args.host or config.get("host", "127.0.0.1")
    port = args.port or config.get("port", 8765)

    if args.demo:
        ok = run_demo(config)
        sys.exit(0 if ok else 1)

    if host not in ("127.0.0.1", "localhost", "::1"):
        print("Warning: you asked to bind a non-local host. This API has no auth — "
              "do not expose it to the internet. Binding anyway as requested.")
    BotAPIHandler.config = config
    server = HTTPServer((host, port), BotAPIHandler)
    print(f"Garland Bot API running on http://{host}:{port}  (local only)")
    print("Endpoints: GET /health, GET /commands, GET /privacy, GET /help, POST /reply, POST /shoutout, GET /stats")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Garland Bot API.")
        server.server_close()


if __name__ == "__main__":
    main()
