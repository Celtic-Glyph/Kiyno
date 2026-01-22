from __future__ import annotations
import io
import typing as t


import discord
from discord import app_commands
from discord.ext import commands

from utils.config import AppConfig
from utils.images import make_welcome_card, paste_avatar_on_card

class WelcomeCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.config: AppConfig = self.bot.get_cog("ConfigHolder").config if self.bot.get_cog("ConfigHolder") else AppConfig.from_env()


    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        print("JOIN EVENT FIRED:", member.name, "in", member.guild.name)
        cfg = self.config
        # Assign roles
        if cfg.auto_role_ids:
            roles_to_add = []
            for rid in cfg.auto_role_ids:
                role = member.guild.get_role(rid)
                if role:
                    roles_to_add.append(role)
            if roles_to_add:
                try:
                    await member.add_roles(*roles_to_add, reason="Auto role on join")
                except discord.Forbidden:
                    pass # lacks permissions or role hierarchy issue
                except discord.HTTPException:
                    pass

        # Welcome message
        if not cfg.welcome_channel_id:
            return
        channel = member.guild.get_channel(cfg.welcome_channel_id)
        if not isinstance(channel, (discord.TextChannel, discord.Thread)):
            return

        color = discord.Color(cfg.embed_hex_color)
        content = f"Welcome {member.mention}!"

        file = None

        if cfg.welcome_use_card:
            # Build card with avatar
            try:
                base = make_welcome_card(member, member.guild.name, cfg.welcome_bg_path)
                avatar_bytes = await member.display_avatar.read() # type: ignore
                card = paste_avatar_on_card(base, avatar_bytes)
                file = discord.File(fp=card, filename="welcome.png")
            except Exception:
                file = None


        embed = discord.Embed(
        title="🎉 A new member appeared!",
        description=f"Welcome **{discord.utils.escape_markdown(member.display_name)}**! enjoy your stay ducling 🦆",
        color=color,
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="Member Count", value=str(member.guild.member_count))


        if file:
            embed.set_image(url="attachment://welcome.png")


        await channel.send(content=content, embed=embed, file=file)


    # Slash command to test welcome
    @app_commands.command(name="testwelcome", description="Send a test welcome card for yourself (admins only)")
    @app_commands.default_permissions(administrator=True)
    async def test_welcome(self, interaction: discord.Interaction):
        member = interaction.user
        cfg = self.config
        color = discord.Color(cfg.embed_hex_color)


        file = None
        if cfg.welcome_use_card:
            try:
                base = make_welcome_card(member, interaction.guild.name if interaction.guild else "Server", cfg.welcome_bg_path)
                avatar_bytes = await member.display_avatar.read() # type: ignore
                card = paste_avatar_on_card(base, avatar_bytes)
                file = discord.File(fp=card, filename="welcome.png")
            except Exception:
                file = None


        embed = discord.Embed(title="Welcome Preview", color=color)
        if file:
            embed.set_image(url="attachment://welcome.png")
        await interaction.response.send_message(embed=embed, file=file, ephemeral=True)


async def setup(bot: commands.Bot):
    # Small holder to expose config to other cogs if needed
    class ConfigHolder(commands.Cog):
        def __init__(self, config: AppConfig):
            self.config = config
    if not bot.get_cog("ConfigHolder"):
        await bot.add_cog(ConfigHolder(AppConfig.from_env()))


    await bot.add_cog(WelcomeCog(bot))