import os
import logging
from dotenv import load_dotenv
from slack_bolt import App
from slack_sdk.errors import SlackApiError

load_dotenv()

from handler import fetch_queue_status

bot_token=os.environ.get("SLACK_BOT_TOKEN")
signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
channel_id=os.environ.get("SLACK_NOTIFICATION_CHANNEL_ID")

app=App(token=bot_token, signing_secret=signing_secret)

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)

def main():

    queue_summary = fetch_queue_status(logger)

    if type(queue_summary) is not dict:                 
        logger.error(f"Request failed, try again later.")
        return

    if queue_summary["status"]=="success":
        text=(f"Total projects: *{queue_summary['total_projects']}*\nProject T1: *{queue_summary['project_t1']}*\nProject T2: *{queue_summary['project_t2']}*\nProject T3: *{queue_summary['project_t3']}*\nFraud Review: *{queue_summary['fraud_review']}*\nOldest: *{queue_summary['oldest_hours']} days*\nTimestamp: *{queue_summary['timestamp']}*\n")
    else:
        logger.error(f"Unexpected response status: {queue_summary['status']}")
        logger.error("Error Occured")

    try:
        app.client.chat_postMessage(channel=channel_id, text=text)
        logger.info("Slack post successful.")
    except SlackApiError as e:
        logger.error(f"Slack post failed: {e.response['error']}")

if __name__ == "__main__":
    main()
