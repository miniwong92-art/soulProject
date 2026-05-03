# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:

- Camera names and locations
- SSH hosts and aliases
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras

- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH

- home-server → 192.168.1.100, user: admin

### TTS

- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

Add whatever helps you do your job. This is your cheat sheet.

---

## Ivan's Setup

### Telegram
- Bot username: **@MiniWong92_bot**
- Bot id: 8530636149
- Display name (in Telegram): MiniWong_bot
- Channel account label: `telegram:default`
- Configured via: `openclaw channels add --channel telegram --token <token>`
- Token stored in `~/.openclaw/openclaw.json`
- Mode: polling, token source: config
- Ivan's Telegram chat id: **2095204465** (Ivan Wong)

#### Pairing flow (gotcha I hit on first setup)
Default Telegram DM policy is `pairing`. First time an unknown sender DMs the bot:
1. Bot replies with a setup code (e.g. `YMSGJSZZ`).
2. Operator approves: `openclaw pairing approve telegram <CODE> --notify`.
3. After that, messages route to the agent normally.
List pending: `openclaw pairing list telegram`.

## Related

- [Agent workspace](/concepts/agent-workspace)
