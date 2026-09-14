import os
import asyncio
import discord
import json
from google.cloud import storage
import functions_framework
 
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

GI_NO_GI_BUCKET = "gi-no-gi"
GI_NO_GI_FILE_NAME = "gi-no-gi-info.json"

async def _send_discord_message(discord_token, channel_id, new_type):
    intents = discord.Intents.default()
    client = discord.Client(intents=intents)

    @client.event
    async def on_ready():
        channel = await client.fetch_channel(channel_id)
        assert isinstance(channel, discord.TextChannel)
        await channel.send(f"It's {new_type} week!")
        await client.close()

    await client.start(discord_token)


@functions_framework.http
def main(_):
    discord_token = os.environ.get('DISCORD_TOKEN')
    channel_id = int(os.environ.get('DISCORD_CHANNEL_ID'))

    if not discord_token or not channel_id:
        return 'Environment variables DISCORD_TOKEN and DISCORD_CHANNEL_ID must be set', 500

    storage_client = storage.Client()
    gi_no_gi_bucket = storage_client.bucket(GI_NO_GI_BUCKET)
    gi_no_gi_file = gi_no_gi_bucket.blob(GI_NO_GI_FILE_NAME)

    with gi_no_gi_file.open("r") as f:
        info = json.loads(f.read())

    try:
        week_value = info["type"]
    except KeyError:
        return "No game today", 200

    new_type = 'No Gi' if week_value == 'Gi' else 'Gi'
    info["type"] = new_type

    gi_no_gi_bucket.blob(GI_NO_GI_FILE_NAME).upload_from_string(
        json.dumps(info), content_type="application/json"
    )

    try:
        asyncio.run(_send_discord_message(discord_token, channel_id, new_type))
    except Exception as e:
        return f'Error sending message: {str(e)}', 500

    return 'Message sent successfully', 200


# For local testing
if __name__ == '__main__':
    main(None)