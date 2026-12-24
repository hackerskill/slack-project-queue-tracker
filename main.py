import os
import logging
from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from handler import get_queue_status
from rate_limit import rate_limit

load_dotenv()

app_token=os.environ.get("SLACK_APP_TOKEN")
bot_token=os.environ.get("SLACK_BOT_TOKEN")
signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
base_url=os.environ.get("BASE_URL")
endpoint=f"{base_url}/queue/"
channel_id=os.environ.get("SLACK_NOTIFICATION_CHANNEL_ID")
notifications=os.environ.get("SLACK_NOTIFICATIONS_ENABLED", "False")
rate_limits=os.getenv("SLACK_RATE_LIMITS", "False")

old_projects=None

app=App(token=bot_token, signing_secret=signing_secret)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

@app.command("/queue")
def handle_some_command(ack, respond, command, logger):
    ack()

    logger.info(f"Queue called by {command['user_name']}({command['user_id']}) in channel {command['channel_name']}({command['channel_id']}) using command {command['command']}")

    get_queue_status(respond, logger, endpoint, notifications, old_projects, channel_id, app)

@app.event("app_mention")
def handle_bot_ping(event, say, logger):
    logger.info(f"Queue called by {event["user"]} in channel {event['channel']} using app mention")

    thread_timestamp = event.get("ts")
    respond_fn=lambda text: say(text=text, thread_ts=thread_timestamp)
    user_id = event["user"]

    get_queue_status(respond_fn, logger, endpoint, notifications, old_projects, channel_id, app)

    if rate_limits:
        rate_limit(user_id, logger)

if __name__ == "__main__":
    if app_token:
        SocketModeHandler(app, app_token).start()
    else:
        app.start(port=int(os.environ.get("PORT", 3000)))
