import asyncio
import logging
import os
from typing import Sequence

import discord
from discord.ext import commands
from dotenv import load_dotenv

from utils.config import AppConfig

load_dotenv()

# Basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("bot")

# Intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True # required for on_member_join and role assigning

# Create Bot
bot = commands.Bot(command_prefix=commands.when_mentioned_or("!"), intents=intents)
config = AppConfig.from_env()

async def load_cogs(bot_: commands.Bot, names: Sequence[str]):
    for name in names:
        try:
            await bot_.load_extension(name)
            logger.info("Loaded cog: %s", name)
        except Exception as e:
            logger.exception("Failed to load cog %s: %s", name, e)
            
@bot.event
async def on_ready():
    # Sync slash commands to a specific guild (fast) if provided, otherwise globally (slower)
    try:
        if config.guild_id:
            guild_obj = discord.Object(id=config.guild_id)
            synced = await bot.tree.sync(guild=guild_obj)
            logger.info("Synced %d app commands to guilds %s", len(synced), config.guild_id)
        else:
            synced = await bot.tree.sync()
            logger.info("Synced %d gobal app commands", len(synced))
    except Exception:
        logger.exception("Command sync error")

    activity = discord.Game(name="Duck Hunt")
    await bot.change_presence(status=discord.Status.online, activity=activity)
    logger.info("Logged in as %s (%s)", bot.user, bot.user.id)

from discord import app_commands

@bot.tree.command(name="ping", description="Check if slash commands work")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong!")


async def main():
    #Load cogs
    await load_cogs(bot, [
        "cogs.welcome",
        "cogs.moderation",
    ])

    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN missing in enviroment")
    
    async with bot:
        await bot.start(token)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot shut down by user")