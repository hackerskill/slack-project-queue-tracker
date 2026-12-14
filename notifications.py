def new_project_update(total_projects, old_projects, project_t1, project_t2, project_t3, fraud_review, logger, channel_id, app):

    if old_projects is None:
        old_projects = total_projects
        logger.info(f"Initialized baseline old_projects to {total_projects}")
        return

    if total_projects>old_projects:
        logger.info(f"New project detected. Total projects: {total_projects}, Old projects: {old_projects}")
        app.client.chat_postMessage(
        channel=channel_id,
        text=f"🚨 New project added! Total projects increased to {total_projects}\n*Updated Queue Status:*\nProject T1: *{project_t1}*\nProject T2: *{project_t2}*")
    else:
        logger.info(f"No new project detected. Total projects: {total_projects}, Old projects: {old_projects}")
    old_projects=total_projects

    projects={
        "Project T1": project_t1,
        "Project T2": project_t2,
        "Project T3": project_t3,
        "Fraud Review": fraud_review,
    }

    for name, count in projects.items():
        if count == 0:
            logger.info(f"{name} is empty.")
            app.client.chat_postMessage(
                channel=channel_id,
                text=f"🚨 Project {name} queue is empty!\n*Updated Queue Status:*\nTotal projects: *{total_projects}*\nProject T1: *{project_t1}*\nProject T2: *{project_t2}*"
            )
