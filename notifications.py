def new_project_update(queue_summary, old_projects, logger):

    if old_projects is None:
        old_projects = queue_summary["total_projects"]
        logger.info(f"Initialized baseline old_projects to {old_projects}")
        return ""

    if queue_summary["total_projects"]>old_projects:
        logger.info(f"New project detected. Total projects: {queue_summary['total_projects']}, Old projects: {old_projects}")
        return (f"🚨 New project added! Total projects increased to {queue_summary['total_projects']}\n*Updated Queue Status:*\nProject T1: *{queue_summary['project_t1']}*\nProject T2: *{queue_summary['project_t2']}*")
    else:
        logger.info(f"No new project detected. Total projects: {queue_summary['total_projects']}, Old projects: {old_projects}")
    old_projects=queue_summary["total_projects"]

    for name, count in queue_summary.items():
        if name in ["status", "timestamp"]:
            break

        if count == 0:
            logger.info(f"{name} is empty.")
            return f"🚨 Project {name} queue is empty!\n*Updated Queue Status:*\nTotal projects: *{queue_summary['total_projects']}*\nProject T1: *{queue_summary['project_t1']}*\nProject T2: *{queue_summary['project_t2']}*\nProject T3: *{queue_summary['project_t3']}*\nFraud Review: *{queue_summary['fraud_review']}*"
