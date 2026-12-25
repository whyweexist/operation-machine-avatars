"""Storage policy for the mixed leads collection."""

class LeadsRepository:
    def __init__(self, db):
        self.collection = db["leads"]

    @staticmethod
    def _active(user_id, project_id, kind):
        return {"user_id": user_id, "project_id": project_id,
                "kind": kind, "deleted_at": None}

    def config(self, user_id, project_id):
        return self.collection.find_one(self._active(user_id, project_id, "config"))

    def save_config(self, user_id, project_id, payload):
        key = self._active(user_id, project_id, "config")
        self.collection.update_one(key, {"$set": {**payload, **key}}, upsert=True)
        return self.collection.find_one(key)

    def add(self, doc):
        return self.collection.insert_one(doc)

    def records(self, user_id, project_id):
        return self.collection.find(self._active(user_id, project_id, "lead"))
