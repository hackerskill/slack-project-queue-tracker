import os
import requests
import time
from datetime import datetime
from notifications import new_project_update

def parse_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "True"}
    return bool(value)

base_url=os.environ.get("BASE_URL")
endpoint=f"{base_url}/queue/"
channel_id=os.environ.get("SLACK_NOTIFICATION_CHANNEL_ID")
notifications=parse_bool(os.environ.get("SLACK_NOTIFICATIONS_ENABLED", "False"))

def fetch_queue_status(logger):
    max_attempts=3
    for attempt in range(max_attempts):
        try:
            response=requests.get(f"{endpoint}", timeout=5)
            if response.status_code==429:
                logger.warning(f"Rate limited (429). Attempt {attempt + 1}/{max_attempts}.")
                retry_after=int(response.headers.get("Retry-After", 1))
                logger.info(f"Too many requests: {response.json()}, retrying in {retry_after} seconds...")
                time.sleep(retry_after)
                continue
            else:
                break
        except requests.exceptions.RequestException as e:
            logger.exception(f"Request failed on attempt {attempt + 1}: {e}.")

            if attempt < max_attempts - 1:
                time.sleep(1)
                continue
            else:
                logger.error(f"Request failed: {e}, try again later.")
                return

    if response:
        if response.status_code==200:
            data=response.json()

            queue_summary= {
                "status": data.get("status", ""),
                "total_projects": data.get("total_projects", 0),
                "project_t1": data.get("project_t1", 0),
                "project_t2": data.get("project_t2", 0),
                "project_t3": data.get("project_t3", 0),
                "fraud_review": data.get("fraud_review", 0),
                "oldest_hours": (data.get("oldest_hours", 0)) // 24,
                "timestamp": data.get("timestamp", ""),
            }

            timestamp_time=datetime.fromisoformat(queue_summary["timestamp"].replace("Z", "+00:00")) if queue_summary["timestamp"] else None
            queue_summary["timestamp"]=timestamp_time.strftime("%B %d, %Y at %I:%M %p") if timestamp_time else "N/A"

            return queue_summary

        elif response.status_code==400:
            logger.error(f"Bad request: {response.json()}")
        else:
            logger.error(f"Unexpected error: {response.status_code}, {response.json()}")

    return None

def get_queue_status(respond, logger, old_projects, app):
    queue_summary = fetch_queue_status(logger)

    if type(queue_summary) is not dict:                 
        respond(f"Request failed, try again later.")
        return

    if queue_summary["status"]=="success":
        respond(f"Total projects: *{queue_summary['total_projects']}*\nProject T1: *{queue_summary['project_t1']}*\nProject T2: *{queue_summary['project_t2']}*\nProject T3: *{queue_summary['project_t3']}*\nFraud Review: *{queue_summary['fraud_review']}*\nOldest: *{queue_summary['oldest_hours']} days*\nTimestamp: *{queue_summary['timestamp']}*\n")
    else:
        logger.error(f"Unexpected response status: {queue_summary['status']}")
        respond("Error Occured")

    if notifications:
        app.client.chat_postMessage(channel=channel_id, text=new_project_update(queue_summary, old_projects, logger))
