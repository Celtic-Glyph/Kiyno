from __future__ import annotations
import datetime as dt


import discord
from discord import app_commands
from discord.ext import commands


from utils.config import AppConfig


class ModerationCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.config: AppConfig = self.bot.get_cog("ConfigHolder").config if self.bot.get_cog("ConfigHolder") else AppConfig.from_env()
    

    # Utility: log to mod channel if configured
    async def _log(self, embed: discord.Embed):
        cid = self.config.mod_log_channel_id
        if not cid:
            return
        ch = self.bot.get_channel(cid)
        if isinstance(ch, discord.TextChannel):
            try:
                await ch.send(embed=embed)
            except Exception:
                pass

    # /purge
    @app_commands.command(name="purge", description="Delete the last N messages in this channel (max 100).")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def purge(self, interaction: discord.Interaction, count: app_commands.Range[int, 1, 100]):
        channel = interaction.channel
        if not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message("This command must be used in a text channel.", ephemeral=True)
        return
        await interaction.response.defer(ephemeral=True)
        deleted = await channel.purge(limit=count)
        await interaction.followup.send(f"Deleted {len(deleted)} messages.", ephemeral=True)

    # /kick
    @app_commands.command(name="kick", description="Kick a member with an optional reason.")
    @app_commands.checks.has_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, member: discord.Member, reason: str | None = None):
        try:
            await member.kick(reason=reason or f"Kicked by {interaction.user}")
            embed = discord.Embed(title="Member Kicked", description=f"{member} was kicked.", color=discord.Color.orange())
            if reason:
                embed.add_field(name="Reason", value=reason, inline=False)
            await interaction.response.send_message(embed=embed)
            await self._log(embed)
        except discord.Forbidden:
            await interaction.response.send_message("I don't have permission to kick that user.", ephemeral=True)


    # /ban
    @app_commands.command(name="ban", description="Ban a member with an optional reason.")
    @app_commands.checks.has_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, member: discord.Member, reason: str | None = None):
        try:
            await member.ban(reason=reason or f"Banned by {interaction.user}")
            embed = discord.Embed(title="Member Banned", description=f"{member} was banned.", color=discord.Color.red())
            if reason:
                embed.add_field(name="Reason", value=reason, inline=False)
            await interaction.response.send_message(embed=embed)
            await self._log(embed)
        except discord.Forbidden:
            await interaction.response.send_message("I don't have permission to ban that user.", ephemeral=True)


    # /timeout (mute)
    @app_commands.command(name="timeout", description="Timeout (mute) a member for N minutes.")
    @app_commands.checks.has_permissions(moderate_members=True)
    async def timeout(self, interaction: discord.Interaction, member: discord.Member, minutes: app_commands.Range[int, 1, 10080], reason: str | None = None):
        until = discord.utils.utcnow() + dt.timedelta(minutes=int(minutes))
        try:
            await member.timeout(until=until, reason=reason or f"Timeout by {interaction.user}")
            embed = discord.Embed(title="Member Timed Out", description=f"{member} muted for {minutes} minutes.", color=discord.Color.blurple())
            if reason:
                embed.add_field(name="Reason", value=reason, inline=False)
            await interaction.response.send_message(embed=embed)
            await self._log(embed)
        except discord.Forbidden:
            await interaction.response.send_message("I don't have permission to timeout that user.", ephemeral=True)


    # /untimeout
    @app_commands.command(name="untimeout", description="Remove timeout from a member.")
    @app_commands.checks.has_permissions(moderate_members=True)
    async def untimeout(self, interaction: discord.Interaction, member: discord.Member):
        try:
            await member.timeout(until=None, reason=f"Untimeout by {interaction.user}")
            embed = discord.Embed(title="Member Untimed Out", description=f"Timeout removed for {member}.", color=discord.Color.green())
            await interaction.response.send_message(embed=embed)
            await self._log(embed)
        except discord.Forbidden:
            await interaction.response.send_message("I don't have permission to modify that user's timeout.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(ModerationCog(bot))