"""Per-session message counter, shared by every request thread."""

import threading
import time


class SessionCounter:
    def __init__(self):
        self.counts = {}
        self._lock = threading.Lock()

    def incr(self, session_id):
        with self._lock:
            current = self.counts.get(session_id, 0)
            time.sleep(0.0001)  # stands in for a database round trip
            updated = current + 1
            self.counts[session_id] = updated
            return updated
