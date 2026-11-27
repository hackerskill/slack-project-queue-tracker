# slack-project-queue-tracker
A slack bot to track number of project in queue

## Description
A Slack Bot which fetches queue from a base url and can be called using both slash command and app mentions. Supports sending notifications to specific channel.

## Features

1. This can be called using both slash command and app mention.
2. Sends notifications when new project is added or queue hits zero, the channel for this can be set in .env.
3. The variable in the code can be set to toggle the notifications direclty.
4. Automatically threads message when app is used using app mention.
5. Fetches queue directly from API on each call to provide accurate reponses.

## Setup

1. Create a New App on [Slack API Dashboard](https://api.slack.com/apps).

2. Under `OAuth & Permissions`, provide `commands`, `app_mentions:read`, `channels:read`, and `chat:write` Bot Token Scopes.

3. Under `Slash Commands`, create a new command and ensure `Escape channels, users, and links sent to your app` is checked.

4. Install the app from `Install App`

5. Clone the repo

6. **Change `.env.example` to `.env` with the following keys-**
    * Bot User OAuth Token which can be obtained from `OAuth & Permissions`
    * App-Level Tokens which can be obtained from `Basic Information`
    * Base URL
    * Slack Notification Channel ID

7. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

The bot can be used in 2 ways-
1. App mention, pinging the bot gives the response. This reponse is viewable to everyone and is threaded.
2. Using the slash command set in the code like `/queue`, this returns a ephemeral reponse, only visible to the person who used the command.

### Running the Application

Once setup is verified, `main.py` can be run to start the discord bot.
