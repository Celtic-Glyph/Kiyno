# Discord Auto-Role + Welcome + Moderation Bot (Python, discord.py)


A clean, cog-based Discord bot that:


- Automatically assigns roles when members join
- Sends a welcome embed + optional image card (with their avatar)
- Includes essential moderation slash-commands (purge, kick, ban, timeout/untimeout)


## Requirements
- Python 3.10+
- A Discord bot with Privileged Gateway Intents enabled (Server Members & Message Content)


## Setup
1. Create a bot at the Discord Developer Portal, copy the token.
2. Invite it with scopes `bot applications.commands` and permissions including: Manage Roles, Send Messages, Embed Links, Attach Files, Manage Messages, Timeout Members.
3. Clone this project, create `.env` using `.env.example`, and fill IDs.
4. `pip install -r requirements.txt`
5. `python main.py`


## Configuration
All configuration is via environment variables (see `.env.example`).


- `AUTO_ROLE_IDS` is a comma-separated list of numeric role IDs.
- `WELCOME_CHANNEL_ID` is where joins are announced.
- `WELCOME_USE_CARD` toggles the image card.
- `WELCOME_BG_PATH` points to an optional background image (1000x400 recommended).


## Commands
All commands are slash commands:


- `/testwelcome` — Admin-only preview of the welcome card
- `/purge count:<1..100>` — Delete the last N messages (manage_messages)
- `/kick member:<user> [reason]` — Kick user (kick_members)
- `/ban member:<user> [reason]` — Ban user (ban_members)
- `/timeout member:<user> minutes:<1..10080> [reason]` — Timeout user (moderate_members)
- `/untimeout member:<user>` — Remove timeout (moderate_members)


## Notes
- Auto-role happens in `on_member_join`. Ensure the bot's role is higher than the roles you want to grant.
- If slash commands don't appear, set `GUILD_ID` to your server ID for fast per-guild sync, run once, then you can remove it for global.
- If images fail on some hosts without system fonts, PIL will fall back to a default bitmap font.