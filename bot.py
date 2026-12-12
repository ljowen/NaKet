"""NaKet — a Discord bot that reacts to places, sports and food."""
import os

import discord

from detectors import responses_for

TOKEN = os.environ.get("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True  # needed to read what people type

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"NaKet is online as {client.user}")


@client.event
async def on_message(message: discord.Message):
    if message.author.bot:  # never reply to bots (including itself)
        return
    replies = responses_for(message.content)
    if replies:
        await message.channel.send("\n".join(replies))


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set the DISCORD_TOKEN environment variable first.")
    client.run(TOKEN)
