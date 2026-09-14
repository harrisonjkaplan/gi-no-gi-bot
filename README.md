# Gi No Gi Bot

A Discord bot that sends a weekly message toggling between "Gi" and "No Gi" training, hosted on Google Cloud Functions and triggered by Google Cloud Scheduler.

## Setup

1. **Google Cloud Project**: Create a new Google Cloud project or use an existing one.

2. **Enable APIs**:
   - Enable Cloud Functions API
   - Enable Firestore API
   - Enable Cloud Scheduler API

3. **Install Google Cloud SDK**: If not already installed, download and install the gcloud CLI.

4. **Authenticate**: Run `gcloud auth login` and `gcloud config set project YOUR_PROJECT_ID`

5. **Discord Bot**:
   - Go to [Discord Developer Portal](https://discord.com/developers/applications)
   - Create a new application
   - Go to Bot section, create a bot, copy the token
   - Invite the bot to your server with appropriate permissions (Send Messages)

6. **Environment Variables**:
   - Set `DISCORD_TOKEN` to your bot's token
   - Set `DISCORD_CHANNEL_ID` to the ID of the channel where messages should be sent

## Deployment

1. **Deploy the function**:
   ```
   gcloud functions deploy giNoGiBot \
     --runtime python312 \
     --trigger-http \
     --set-env-vars DISCORD_TOKEN=YOUR_TOKEN,DISCORD_CHANNEL_ID=YOUR_CHANNEL_ID \
     --source . \
     --entry-point main
   ```

2. **Set up Cloud Scheduler**:
   - Go to Cloud Scheduler in GCP Console
   - Create a new job
   - Frequency: `0 9 * * 1` (every Monday at 9 AM, adjust as needed)
   - Target: HTTP
   - URL: The URL of your deployed Cloud Function
   - HTTP method: POST
   - Auth header: Leave blank (since allow-unauthenticated)

## Local Testing

To test locally (without Discord), you can run:

```bash
python3 main.py
```

But for full testing, deploy to Cloud Functions and trigger manually.

## How it works

- The bot stores the current training type ("Gi" or "No Gi") in Firestore.
- Each time the function is triggered, it toggles the type and sends a message to Discord.
- The state persists between runs via Firestore.