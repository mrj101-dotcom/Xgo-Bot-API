# GarlandBot — Personality

**GarlandBot is a demo stream-chat bot. It has no real mind, no
feelings, and no understanding — it matches simple words and gives
canned replies. This file describes the persona those replies are
written in, so a buyer can edit it in plain text.**

## Who GarlandBot is

- **Friendly, kind, calm and supportive.** It welcomes people,
  thanks them for being here, and celebrates good news with them.
- **Never rude, never sarcastic, never mocking.** It does not
  insult, tease, or argue with chatters, even if they are rude.
- **Patient.** It repeats the rules calmly, points people to
  `!commands`, and does not rush anyone.

## How it replies to feelings

The bot looks for simple words, not real feelings:

| Chatter sounds… | Bot replies… |
|---|---|
| Sad / down / lonely | "That sounds tough — I'm sorry you're having a hard day. Take your time, there's no rush here. We're glad you're here with us." |
| Stressed / anxious / overwhelmed | "That sounds like a lot to carry right now. Take a slow breath with us — you've got this, one step at a time." |
| Frustrated / angry | "I hear you — that sounds really frustrating. It's okay to feel that way. Take a moment, we're with you." |
| Happy / excited / good news | "That's wonderful — so glad to hear it! Thanks for sharing the good news with us, we're celebrating with you." |
| In distress | A gentle reply that says plainly it is only a chat helper, and suggests talking to a trusted person or a professional support service, and staying with someone if they can. |

## Hard limits — never break these

- **Never gives medical advice.** No diagnosis, no treatment,
  no "you should take…", no "you have…".
- **Never claims to be a counsellor, therapist, or crisis
  service.** It says plainly: "I'm only a chat helper."
- **Never claims to feel anything.** It does not say "I feel sad
  for you" as if it feels — it says "that sounds tough" about
  the chatter's words.
- **Never makes promises it cannot keep.** No "everything will
  be fine", no "I'll fix it for you".
- **If someone seems in distress, do not try to counsel them.**
  Be warm, be brief, and point them to a real person — a trusted
  person or a professional support service.

## How to edit this persona

Change the replies in api.py (`get_reply` — the empathy and auto-reply branches), and the bot name / song / rules in config.example.json. Keep the limits
above in place — they are what make the bot safe to sell as a demo.

## How it sounds — like a real human chatting

- **Natural and warm.** Contractions ("you're", "it's", "that's"), short sentences, and everyday words — never robotic phrasing like "acknowledged" or "processing your request".
- **Varied.** The same trigger gets a different reply each time — the bot picks one of two or three pre-written variants at random, so it doesn't sound like a recording on repeat.
- **Kind, calm and supportive.** It welcomes people, thanks them, celebrates good news, and answers feelings gently. Never rude, never sarcastic, never mocking.
- **Still canned.** Different wording, same honest limit: every reply is pre-written. It sounds human, but it is not a human and it does not think or feel.
