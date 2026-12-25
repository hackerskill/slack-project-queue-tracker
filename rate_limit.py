import os
import json
import threading
from datetime import datetime, timezone

db_path=os.environ.get("RATE_STATE_FILE", "rate_state.json")
user_rate_limit_count=int(os.environ.get("USER_MAX_PER_DAY"))
channel_rate_limit_count=int(os.environ.get("CHANNEL_MAX_PER_HOUR"))

db_lock=threading.Lock()

def load_db():
    try:
        with open(db_path) as file:
            return json.load(file)
    except FileNotFoundError:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        return {
            "global": {"date": today, "count": 0, "hour": 0, "hour_count": 0},
            "users": {},
        }

def save_db(data):
    tmp=db_path+".tmp"
    with open(tmp, "w") as file:
        json.dump(data, file, indent=2)
    os.replace(tmp, db_path)


def sync_hour(logger):
    hour=datetime.now(timezone.utc).hour

    with db_lock:
        db=load_db()
        if db["global"]["hour"] != hour:
            db["global"]["hour"]=hour
            db["global"]["hour_count"]=0
            logger.info(f"Resetting rate limit state for new hour: {hour}")
        else:
            return
        save_db(db)

    return

def reset_if_new_day(logger):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    with db_lock:
        db=load_db()
        if db["global"]["date"] != today:
            db={
            "global": {"date": today, "count": 0, "hour": 0, "hour_count": 0},
            "users": {},
            }
            logger.info(f"Resetting rate limit state for new day: {today}")

        else:
            return
        save_db(db)

def rate_limit(user_id, logger):

    reset_if_new_day(logger)
    sync_hour(logger)

    with db_lock:
        db=load_db()
        db["global"]["count"]+=1
        if user_id not in db["users"]:
            db["users"][user_id]={"count": 1}
            db["global"]["hour_count"]+=1
            save_db(db)
            return False
        else:
            if db["users"][user_id]["count"] >= user_rate_limit_count or db["global"]["hour_count"] >= channel_rate_limit_count:
                logger.info(f"Rate limit exceeded.")
                save_db(db)
                return True
            else:
                db["users"][user_id]["count"]+=1
                db["global"]["hour_count"]+=1
                save_db(db)
        print(db)
