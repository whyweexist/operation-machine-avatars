"""Per-user token usage dashboard data."""

from avatars.auth import verify_jwt
from avatars.http import HTTPException, Response
from avatars.tokens import count_tokens


def user_usage(db, user_id, headers):
    caller = verify_jwt(headers)
    if caller != user_id:
        raise HTTPException(403, "Token does not belong to this user")

    projects = db["projects"].find({"user_id": user_id})
    # One message query for all of the caller's projects, avoiding N+1 reads.
    messages = db["messages"].find({"user_id": user_id})

    messages_by_project = {}
    for message in messages:
        messages_by_project.setdefault(message["project_id"], []).append(message["text"])

    result_projects = []
    for project in projects:
        project_messages = messages_by_project.get(project["project_id"], [])
        result_projects.append({
            "project_id": project["project_id"],
            "messages": len(project_messages),
            "tokens": count_tokens(project_messages),
        })

    return Response(200, {
        "user_id": user_id,
        "projects": result_projects,
        "total_tokens": sum(project["tokens"] for project in result_projects),
    })
