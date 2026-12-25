"""Lead business rules independent of HTTP response formatting."""
from datetime import datetime, timezone
from avatars.auth import verify_jwt
from avatars.http import HTTPException


def timestamp():
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat()


class LeadsService:
    def __init__(self, repository):
        self.repository = repository

    def config(self, user_id, project_id):
        doc = self.repository.config(user_id, project_id)
        if doc is None:
            raise HTTPException(404, "No data found for the given user_id and project_id")
        return doc

    def save(self, payload, headers):
        caller = verify_jwt(headers)
        user_id = payload["user_id"].strip()
        if caller != user_id:
            raise HTTPException(403, "Token does not belong to this user")
        data = {k: v for k, v in payload.items() if k not in {"_id", "id"}}
        data["updated_at"] = timestamp()
        return self.repository.save_config(user_id, payload["project_id"].strip(), data)

    def add(self, form):
        doc = {k: v for k, v in form.items() if v is not None and k not in {"_id", "id", "deleted_at"}}
        doc.update(kind="lead", created_at=timestamp())
        doc["id"] = str(self.repository.add(doc))
        return doc

    def records(self, user_id, project_id):
        return self.repository.records(user_id, project_id)
